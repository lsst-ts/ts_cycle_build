FROM almalinux:9

RUN dnf upgrade --refresh -y && dnf clean all

ARG UID=73006
ARG GID=73006

LABEL maintainer Tiago Ribeiro <tribeiro@lsst.org>

ENV USER ${USER:-saluser}
ENV HOME /home/saluser
ENV WORKDIR /opt/lsst/software/stack

USER root

RUN dnf install -y mesa-libEGL

RUN groupadd --gid ${GID} saluser && \
  adduser -u ${UID} -m -g ${GID} -s /bin/bash saluser

RUN if [ -d "$HOME/.cache" ]; then \
    chown -R saluser:saluser "$HOME/.cache"; \
    fi

# Copy entrypoint and helper scripts with proper ownership and permissions
COPY --chown=${UID}:${GID} --chmod=0755 deploy-env/lsstsqre/startup.sh ${HOME}/.startup.sh
COPY --chown=${UID}:${GID} --chmod=0755 deploy-env/lsstsqre/setup_sal_env.sh ${HOME}/.setup_sal_env.sh
COPY --chown=${UID}:${GID} --chmod=0755 develop-env/scripts/checkout-repo.sh ${HOME}/.checkout_repo.sh
COPY --chown=${UID}:${GID} --chmod=0755 common/wait_obsenv_sidecar.sh ${HOME}/.wait_obsenv_sidecar.sh
COPY --chown=${UID}:${GID} --chmod=0644 common/conda_package_spec.sh ${HOME}/.conda_package_spec.sh
COPY --chown=${UID}:${GID} --chmod=0644 deploy-env/lsstsqre/astroquery.cfg ${HOME}/.astropy/config/astroquery.cfg

# Prepare workspace directories and install system packages
RUN mkdir -p ${WORKDIR} && \
    touch ${WORKDIR}/ospl_env.sh && \
    chown -R ${UID}:${GID} ${HOME}/.astropy ${WORKDIR} && \
    dnf install -y git make gcc-c++ procps-ng which && \
    dnf clean all

# Make sure that saluser can use the ping command
RUN if [ -f "/bin/ping" ]; then \
    setcap cap_net_raw+ep /bin/ping; \
  fi

USER saluser

WORKDIR ${WORKDIR}

ARG stack

RUN curl -LO https://ls.st/lsstinstall && \
  bash lsstinstall -T ${stack}

RUN ${WORKDIR}/conda/bin/conda env list | awk '{print $1}' | grep '^lsst-scipipe-' | head -n1 > /tmp/env_name && \
    ENV_NAME=$(cat /tmp/env_name) && \
    GDAL_VERSION=$(${WORKDIR}/conda/bin/conda list -n "$ENV_NAME" | awk '$1 == "gdal" || $1 == "libgdal" || $1 == "libgdal-core" { print $2; exit }') && \
    if [ -z "$GDAL_VERSION" ] || ! printf '%s\n%s\n' 3.13 "$GDAL_VERSION" | sort -V -C; then \
      ${WORKDIR}/conda/bin/conda install -n "$ENV_NAME" -y gdal=3.10; \
    fi

RUN source ./loadLSST.bash && \
  eups distrib install -t ${stack} lsst_distrib

# Workaround for pin on python-confluent-kafka.
# RUN sed -i 's/    "python-confluent-kafka >=1.9.2,<2",/    "python-confluent-kafka >=1.9.2",/' conda/envs/lsst-scipipe-9.0.0/conda-meta/rubin-env-nosysroot*

ARG ts_xml
ARG ts_idl
ARG ts_utils
ARG ts_salobj
ARG librdkafka
ARG python_confluent_kafka

ENV QT_API="PySide6"
ENV PYTEST_QT_API="PySide6"

WORKDIR ${HOME}

RUN source ${HOME}/.setup_sal_env.sh && \
  conda config --add channels lsstts/label/dev && \
  conda config --add channels lsstts/label/rc && \
  conda config --add channels lsstts && \
  conda config --add channels conda-forge && \
  conda config --set solver libmamba

RUN source ${HOME}/.setup_sal_env.sh && \
  conda install -y python-confluent-kafka=${python_confluent_kafka} && \
  conda install -y librdkafka=${librdkafka}

RUN source ${HOME}/.setup_sal_env.sh && \
  conda install -y cython && \
  conda install -y pyopenssl

COPY --chown=saluser:saluser --chmod=0644 deploy-env/lsstsqre/usercustomize.py ${HOME}/.usercustomize.py

# TODO (SSW-3280): Remove workaround to astropy iers download if this is ever fixed.
RUN source ${HOME}/.setup_sal_env.sh && \
    USER_SITE=$(python -c "import site; print(site.getusersitepackages())") && \
    mkdir -p "$USER_SITE" && \
    mv ${HOME}/.usercustomize.py "$USER_SITE/usercustomize.py" && \
    chown -R saluser:saluser /home/saluser/.local

RUN source ${HOME}/.setup_sal_env.sh && \
  source ${HOME}/.conda_package_spec.sh && \
  ts_xml_spec=$(conda_package_spec ts-xml "${ts_xml}") && \
  ts_salobj_spec=$(conda_package_spec ts-salobj "${ts_salobj}") && \
  ts_idl_spec=$(conda_package_spec ts-idl "${ts_idl}") && \
  ts_utils_spec=$(conda_package_spec ts-utils "${ts_utils}") && \
  conda install -y \
  "${ts_xml_spec}" \
  "${ts_salobj_spec}" \
  "${ts_idl_spec}" \
  "${ts_utils_spec}" \
  pyopenssl && \
  salobj_path=$(python -c 'from lsst.ts import salobj; import pathlib; print(pathlib.Path(salobj.__file__).parents[0])') && \
  eups declare -m none -r ${salobj_path} ts_salobj ${ts_salobj}  && \
  idl_path=$(python -c 'from lsst.ts import idl; import pathlib; print(pathlib.Path(idl.__file__).parents[0])') && \
  eups declare -m none -r ${idl_path} ts_idl ${ts_idl}

# TODO (DM-43904): Remove command to explicity downgrade jaraco.context once this is fixed.
RUN source ./.setup_sal_env.sh && \
    conda install -y jaraco.context=4

USER saluser

WORKDIR /home/saluser/

LABEL stack=${stack} \
  ts_xml=${ts_xml} \
  ts_idl=${ts_idl} \
  ts_utils=${ts_utils} \
  ts_salobj=${ts_salobj}

ENTRYPOINT ["/home/saluser/.startup.sh"]
