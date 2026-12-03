#!/usr/bin/env bash

source $HOME/.setup_sal_env.sh

# Run the observatory state REST API web server.
run_observatorystate &

pid="$!"

wait ${pid}
