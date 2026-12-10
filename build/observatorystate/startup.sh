#!/usr/bin/env bash

source $HOME/.setup_sal_env.sh

set -eu

# Update the database schema
alembic upgrade head

# Run the observatory state REST API web server.
run_observatorystate &

pid="$!"

wait ${pid}
