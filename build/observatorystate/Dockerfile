ARG cycle
ARG hub

FROM ${hub}/deploy-env:${cycle}

LABEL maintainer="Sebastian Aranda <sebastian.aranda@noirlab.edu>"

WORKDIR /home/saluser/

ARG ts_observatorystate

RUN source /home/saluser/.setup_sal_env.sh && \
    conda install -y -c lsstts \
    "$(conda_package_spec ts-observatorystate "${ts_observatorystate}")"

# Handle alembic migrations files
RUN git clone https://github.com/lsst-ts/ts_observatorystate

WORKDIR /home/saluser/ts_observatorystate
RUN /home/saluser/.checkout_repo.sh ${ts_observatorystate}
WORKDIR /home/saluser/

RUN cp -R /home/saluser/ts_observatorystate/alembic /home/saluser/alembic
RUN cp /home/saluser/ts_observatorystate/alembic.ini /home/saluser/alembic.ini
RUN rm -rf /home/saluser/ts_observatorystate

LABEL ts_observatorystate=${ts_observatorystate}

COPY startup.sh /home/saluser/.startup.sh 
USER root
RUN chown saluser:saluser /home/saluser/.startup.sh && \
    chmod a+x /home/saluser/.startup.sh
USER saluser
