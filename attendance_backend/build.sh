#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py migrate --noinput

python manage.py collectstatic --noinput


#!/usr/bin/env bash

set -o errexit

python manage.py collectstatic --no-input
python manage.py migrate
python manage.py create_admin