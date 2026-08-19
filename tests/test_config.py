# -*- coding: utf-8 -*-
"""Test configs."""
from conduit.app import create_app
from conduit.settings import DevConfig, ProdConfig


def test_production_config():
    """Production config."""
    app = create_app(ProdConfig)
    assert app.config['ENV'] == 'prod'
    assert not app.config['DEBUG']


def test_dev_config():
    """Development config."""
    app = create_app(DevConfig)
    assert app.config['ENV'] == 'dev'
    assert app.config['DEBUG']


def test_health_endpoint():
    """The rebuilt artifact exposes a dependency-free health check."""
    app = create_app(DevConfig)
    response = app.test_client().get('/health')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'ok'}
