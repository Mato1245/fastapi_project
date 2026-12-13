from .utils import *
from ..routers.auth import get_current_user
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(test_user):
    response = client.get('/users/user')                         # users router has the /users prefix
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['user_name'] == test_user.user_name     # matches whatever the fixture created
    assert response.json()['email'] == test_user.email
    assert response.json()['first_name'] == test_user.first_name
    assert response.json()['last_name'] == test_user.last_name
    assert response.json()['role'] == test_user.role
    assert response.json()['phone_number'] == test_user.phone_number


def test_change_password_success(test_user):
    response = client.put('/users/password', json={
        'username': test_user.user_name,                      # required by the request model
        'password': 'testpassword',                          # matches the fixture's password
        'new_password': 'newpassword',
    })
    assert response.status_code == status.HTTP_204_NO_CONTENT, response.json()

    db = TestingSessionLocal()
    user = db.query(Users).filter(Users.id == test_user.id).first()
    assert bcrypt_Context.verify('newpassword', user.hashed_password)   # new password works
    db.close()


def test_change_password_invalid_current_password(test_user):
    response = client.put('/users/password', json={
        'username': test_user.user_name,                      # required by the request model
        'password': 'wrongpassword',                         # wrong current password
        'new_password': 'newpassword',
    })
    assert response.status_code == status.HTTP_401_UNAUTHORIZED, response.json()
    assert response.json() == {'detail': 'Error on password change'}   # match your endpoint's message


def test_change_phone_number_success(test_user):
    response = client.put('/users/phone_number/0411111111')  # new number in the URL
    assert response.status_code == status.HTTP_204_NO_CONTENT    # 204 = changed

    db = TestingSessionLocal()                                # confirm it was saved
    user = db.query(Users).filter(Users.id == test_user.id).first()
    assert user.phone_number == '0411111111'
    db.close()

