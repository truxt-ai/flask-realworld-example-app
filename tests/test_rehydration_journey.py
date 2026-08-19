# coding: utf-8

from flask import url_for


def test_register_publish_read_and_delete_journey(testapp):
    registered = testapp.post_json(url_for('user.register_user'), {
        'user': {
            'username': 'rehydration-demo',
            'email': 'rehydration@example.com',
            'password': 'bounded-demo-password',
        }
    })
    token = registered.json['user']['token']
    authorization = {'Authorization': 'Token {}'.format(token)}

    current_user = testapp.get(url_for('user.get_user'), headers=authorization)
    assert current_user.json['user']['email'] == 'rehydration@example.com'

    created = testapp.post_json(url_for('articles.make_article'), {
        'article': {
            'title': 'Rehydration contract journey',
            'description': 'A named API boundary for the Python 3.14 candidate.',
            'body': 'The client-visible workflow still works after the runtime upgrade.',
            'tagList': ['rehydration', 'python-3.14'],
        }
    }, headers=authorization)
    article = created.json['article']
    slug = article['slug']

    assert article['title'] == 'Rehydration contract journey'
    assert article['author']['username'] == 'rehydration-demo'

    listed = testapp.get(url_for('articles.get_articles', author='rehydration-demo'))
    assert listed.json['articlesCount'] == 1
    assert listed.json['articles'][0]['slug'] == slug

    fetched = testapp.get(url_for('articles.get_article', slug=slug))
    assert fetched.json['article']['body'] == article['body']

    deleted = testapp.delete(url_for('articles.delete_article', slug=slug), headers=authorization)
    assert deleted.status_int == 200

    missing = testapp.get(url_for('articles.get_article', slug=slug), expect_errors=True)
    assert missing.status_int == 404
