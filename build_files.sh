#!/bin/bash
pip install -r requirements.txt
python3 ecommerce/manage.py collectstatic --noinput
