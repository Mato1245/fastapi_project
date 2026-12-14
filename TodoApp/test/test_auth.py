from .utils import *
from ..routers.auth import get_db, authenticate_user, create_access_token, SECRET_KEY, ALGORITHM, get_current_user
from jose import jwt
from datetime import timedelta
from fastapi import HTTPException


def test_authenticated_user(test_user):
    db = TestingSessionLocal()                                                       # open a session on the test database

    authenticated_user = authenticate_user(test_user.user_name, 'testpassword', db)  # correct username and password
    assert authenticated_user is not None                                            # a user should be returned
    assert authenticated_user.user_name == test_user.user_name                       # and it should be the right user

    non_existent_user = authenticate_user("Wrongusername", 'testpassword', db)       # username not in the database
    assert non_existent_user is False                                                # login should fail

    wrong_password_user = authenticate_user(test_user.user_name, 'wrongpassword', db) # right username, wrong password
    assert wrong_password_user is False  # login should fail


def test_create_access_token():
    user_name = 'testuser'                                                  # values to put into the token
    user_id = 1
    role = 'user'
    expires_delta = timedelta(days=1)                                       # token valid for one day

    token = create_access_token(user_name, user_id, role, expires_delta)    # build the JWT

    decoded_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={'verify_signature': False})  # read the claims back out

    assert decoded_token['sub'] == user_name                        # username stored as 'sub'
    assert decoded_token['id'] == user_id                           # user id stored as 'id'
    assert decoded_token['role'] == role                            # role stored as 'role'


@pytest.mark.asyncio                                                # lets pytest run this async test
async def test_get_current_user_valid_token():
    payload = {'sub': 'testuser', 'id': 1, 'role': 'admin'}         # all required claims present
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)    # sign it like the app would

    user = await get_current_user(token=token)                      # call the dependency directly with the token

    assert user == {'username': 'testuser', 'user_id': 1, 'role': 'admin'}  # returned user matches the token


@pytest.mark.asyncio                                                # lets pytest run this async test
async def test_get_current_user_missing_payload():
    encode = {'role': 'user'}                                       # no 'sub' or 'id', so the user can't be identified
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)     # sign the incomplete token

    with pytest.raises(HTTPException) as excinfo:                   # expect the call below to raise
        await get_current_user(token=token)                         # should reject the token

    assert excinfo.value.status_code == 401                         # unauthorised
    assert excinfo.value.detail == 'Could not validate user.'       # exact error message from the app