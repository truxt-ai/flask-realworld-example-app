.. image:: image.png

Flask RealWorld API
===================

This application targets Python 3.13 and uses the checked-in
``requirements`` files as the supported install surface.

Quickstart
----------

Create and activate a Python 3.13 virtual environment, then install the
development dependency set:

.. code-block:: bash

    python3.13 -m venv .venv
    .venv/bin/python -m pip install --upgrade pip
    .venv/bin/python -m pip install -r requirements/dev.txt

Set your app secret and Flask entrypoint before running application commands:

.. code-block:: bash

    export CONDUIT_SECRET='something-really-secret'
    export FLASK_APP=autoapp.py
    export FLASK_DEBUG=1

To run the web application:

.. code-block:: bash

    .venv/bin/python -m flask run --with-threads

Running Tests
-------------

The preserved test entrypoint is:

.. code-block:: bash

    FLASK_APP=autoapp.py FLASK_DEBUG=1 .venv/bin/python -m flask test

The command delegates to pytest and exits with pytest's status code.

Dependency Baseline
-------------------

The production dependency baseline is fully pinned in
``requirements/prod.txt``. The development and test baseline is fully pinned in
``requirements/dev.txt`` and includes the production file. ``requirements.txt``
remains a production redirect for platforms that install from the repository
root.

The Python 3.13 baseline dependency families are:

* Flask 3.1.x
* Flask-SQLAlchemy 3.1.x
* SQLAlchemy 2.0.x
* Flask-JWT-Extended 4.7.x
* Marshmallow 4.3.x
* Psycopg 3.3.x
* Gunicorn, pytest, WebTest, factory-boy, and Faker

``psycopg2`` is no longer part of the supported dependency graph. Production
``DATABASE_URL`` values that use ``postgres://`` or bare ``postgresql://`` are
normalized to ``postgresql+psycopg://``. URLs that already include an explicit
SQLAlchemy driver are left unchanged.

The pinned requirements files are the repository's baseline software bill of
materials for this modernization step. Refresh them deliberately in reviewable
commits so dependency and security scan changes remain attributable.

Unsupported Legacy Paths
------------------------

Pipenv is retired for this repository; ``Pipfile`` and ``Pipfile.lock`` are no
longer supported install inputs. Vagrant provisioning and Travis CI runtime
declarations have also been removed. CircleCI is the documented CI path and
installs ``requirements/dev.txt`` on Python 3.13 before running dependency,
import, and ``flask test`` checks.

Deployment
----------

In production, leave ``FLASK_DEBUG`` unset or set it to ``0`` so that
``ProdConfig`` is used. Set ``DATABASE_URL`` to the PostgreSQL connection URI.
Heroku-style ``postgres://`` URLs are accepted and normalized to the Psycopg 3
SQLAlchemy driver.

The existing ``Procfile`` and Gunicorn entrypoint remain compatible with the
requirements-based install path.

Shell
-----

To open the interactive shell:

.. code-block:: bash

    .venv/bin/python -m flask shell

By default, the shell exposes the Flask ``app`` and model classes.

Migrations
----------

When a database migration needs to be made:

.. code-block:: bash

    .venv/bin/python -m flask db migrate
    .venv/bin/python -m flask db upgrade

For the full migration command reference:

.. code-block:: bash

    .venv/bin/python -m flask db --help

Known Follow-Up Compatibility Work
----------------------------------

This baseline intentionally keeps the story focused on reproducible Python
3.13 installation, CI execution, and import/runtime glue. Broader behavior
migrations remain follow-up work, including endpoint-level Flask-JWT-Extended
4.x authentication behavior, Marshmallow 4 serialization and validation
semantics, and SQLAlchemy 2 query/model behavior beyond the import and
configuration path exercised here.
