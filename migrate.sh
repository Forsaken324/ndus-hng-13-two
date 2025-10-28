message=$1 # element at postion 1 after the script is called

if [ -z "$message"]; then   
    echo 'Please provide a migration message'
    echo 'Example ./migrate.sh \"initial migration"'
    exit 1
fi

alembic revision --autogenerate -m "$message"

alembic upgrade head


