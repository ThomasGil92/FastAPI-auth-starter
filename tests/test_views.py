"""Tests d'intégration pour les endpoints de l'API.

Ces tests vérifient que chaque endpoint retourne les bonnes réponses
avec les données nécessaires et les codes de statut appropriés.
"""

import pytest
from fastapi import status
from repositories.role_repository import create_role
from repositories.user_repository import create_user
from dependencies.auth import create_access_token
from datetime import timedelta


class TestTokenEndpoint:
    """Tests pour l'endpoint POST /token (authentification)."""
    
    @pytest.mark.asyncio
    async def test_login_success(self, sync_client, test_db):
        """Test de connexion réussie avec des identifiants valides."""
        await create_role(test_db, "user")
        await create_user(
            db=test_db,
            email="test@example.com",
            username="testuser",
            hashed_password="password123",
            role_name="user"
        )
        
        response = sync_client.post(
            "/token",
            data={
                "username": "test@example.com",
                "password": "password123"
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        json_data = response.json()
        assert "access_token" in json_data
        assert json_data["token_type"] == "bearer"
        assert isinstance(json_data["access_token"], str)
        assert len(json_data["access_token"]) > 0
    
    @pytest.mark.asyncio
    async def test_login_invalid_email(self, sync_client, test_db):
        """Test de connexion avec un email invalide."""
        response = sync_client.post(
            "/token",
            data={
                "username": "nonexistent@example.com",
                "password": "password123"
            }
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        json_data = response.json()
        assert json_data["detail"] == "Incorrect email or password"
    
    @pytest.mark.asyncio
    async def test_login_invalid_password(self, sync_client, test_db):
        """Test de connexion avec un mot de passe invalide."""
        await create_role(test_db, "user")
        await create_user(
            db=test_db,
            email="test@example.com",
            username="testuser",
            hashed_password="password123",
            role_name="user"
        )
        
        response = sync_client.post(
            "/token",
            data={
                "username": "test@example.com",
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        json_data = response.json()
        assert json_data["detail"] == "Incorrect email or password"


class TestRegisterEndpoint:
    """Tests pour l'endpoint POST /register (inscription)."""
    
    @pytest.mark.asyncio
    async def test_register_success(self, sync_client, test_db):
        """Test d'inscription réussie avec des données valides."""
        await create_role(test_db, "user")
        
        response = sync_client.post(
            "/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "securepassword",
                "role": "user"
            }
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        json_data = response.json()
        assert json_data["username"] == "newuser"
        assert json_data["email"] == "newuser@example.com"
        assert json_data["role"] == "user"
        assert json_data["is_active"] is True
        assert "id" in json_data
        assert "password" not in json_data
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, sync_client, test_db):
        """Test d'inscription avec un email déjà existant."""
        await create_role(test_db, "user")
        await create_user(
            db=test_db,
            email="existing@example.com",
            username="existinguser",
            hashed_password="password123",
            role_name="user"
        )
        
        response = sync_client.post(
            "/register",
            json={
                "username": "newuser",
                "email": "existing@example.com",
                "password": "password123",
                "role": "user"
            }
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        json_data = response.json()
        assert json_data["detail"] == "User already exists"
    
    @pytest.mark.asyncio
    async def test_register_invalid_role(self, sync_client, test_db):
        """Test d'inscription avec un rôle inexistant."""
        response = sync_client.post(
            "/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "password123",
                "role": "nonexistent_role"
            }
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "detail" in response.json()
        assert response.json()["detail"] == "Role not found"


class TestUsersMeEndpoint:
    """Tests pour l'endpoint GET /users/me/ (profil utilisateur)."""
    
    @pytest.mark.asyncio
    async def test_get_current_user_success(self, sync_client, test_db):
        """Test de récupération du profil utilisateur avec un token valide."""
        await create_role(test_db, "user")
        user = await create_user(
            db=test_db,
            email="test@example.com",
            username="testuser",
            hashed_password="password123",
            role_name="user"
        )
        
        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=timedelta(minutes=30)
        )
        
        response = sync_client.get(
            "/users/me/",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        json_data = response.json()
        assert json_data["email"] == "test@example.com"
        assert json_data["username"] == "testuser"
        assert json_data["role"] == "user"
        assert json_data["is_active"] is True
        assert "id" in json_data
    
    @pytest.mark.asyncio
    async def test_get_current_user_no_token(self, sync_client, test_db):
        """Test de récupération du profil sans token d'authentification."""
        response = sync_client.get("/users/me/")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        json_data = response.json()
        assert json_data["detail"] == "Not authenticated"
    
    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, sync_client, test_db):
        """Test de récupération du profil avec un token invalide."""
        response = sync_client.get(
            "/users/me/",
            headers={"Authorization": "Bearer invalid_token_here"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        json_data = response.json()
        assert json_data["detail"] == "Could not validate credentials"


class TestRolesEndpoint:
    """Tests pour l'endpoint POST /roles (création de rôle)."""
    
    @pytest.mark.asyncio
    async def test_create_role_as_admin(self, sync_client, test_db):
        """Test de création de rôle par un administrateur."""
        await create_role(test_db, "admin")
        admin_user = await create_user(
            db=test_db,
            email="admin@example.com",
            username="admin",
            hashed_password="adminpass",
            role_name="admin"
        )
        
        access_token = create_access_token(
            data={"sub": admin_user.email},
            expires_delta=timedelta(minutes=30)
        )
        
        response = sync_client.post(
            "/roles",
            json={"name": "moderator"},
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        json_data = response.json()
        assert json_data["name"] == "moderator"
        assert "id" in json_data
    
    @pytest.mark.asyncio
    async def test_create_role_duplicate(self, sync_client, test_db):
        """Test de création d'un rôle déjà existant."""
        await create_role(test_db, "admin")
        await create_role(test_db, "user")
        admin_user = await create_user(
            db=test_db,
            email="admin@example.com",
            username="admin",
            hashed_password="adminpass",
            role_name="admin"
        )
        
        access_token = create_access_token(
            data={"sub": admin_user.email},
            expires_delta=timedelta(minutes=30)
        )
        
        response = sync_client.post(
            "/roles",
            json={"name": "user"},
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        json_data = response.json()
        assert json_data["detail"] == "Role already exists"
    
    @pytest.mark.asyncio
    async def test_create_role_as_non_admin(self, sync_client, test_db):
        """Test de création de rôle par un utilisateur non-admin."""
        await create_role(test_db, "user")
        user = await create_user(
            db=test_db,
            email="user@example.com",
            username="regularuser",
            hashed_password="userpass",
            role_name="user"
        )
        
        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=timedelta(minutes=30)
        )
        
        response = sync_client.post(
            "/roles",
            json={"name": "moderator"},
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        json_data = response.json()
        assert json_data["detail"] == "Insufficient permissions"
    
    @pytest.mark.asyncio
    async def test_create_role_no_token(self, sync_client, test_db):
        """Test de création de rôle sans token d'authentification."""
        response = sync_client.post(
            "/roles",
            json={"name": "moderator"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestAdminEndpoint:
    """Tests pour l'endpoint GET /admin (route protégée admin)."""
    
    @pytest.mark.asyncio
    async def test_admin_route_as_admin(self, sync_client, test_db):
        """Test d'accès à la route admin par un administrateur."""
        await create_role(test_db, "admin")
        admin_user = await create_user(
            db=test_db,
            email="admin@example.com",
            username="admin",
            hashed_password="adminpass",
            role_name="admin"
        )
        
        access_token = create_access_token(
            data={"sub": admin_user.email},
            expires_delta=timedelta(minutes=30)
        )
        
        response = sync_client.get(
            "/admin",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        json_data = response.json()
        assert json_data["message"] == "Welcome admin"
    
    @pytest.mark.asyncio
    async def test_admin_route_as_non_admin(self, sync_client, test_db):
        """Test d'accès à la route admin par un utilisateur non-admin."""
        await create_role(test_db, "user")
        user = await create_user(
            db=test_db,
            email="user@example.com",
            username="regularuser",
            hashed_password="userpass",
            role_name="user"
        )
        
        access_token = create_access_token(
            data={"sub": user.email},
            expires_delta=timedelta(minutes=30)
        )
        
        response = sync_client.get(
            "/admin",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        json_data = response.json()
        assert json_data["detail"] == "Insufficient permissions"
    
    @pytest.mark.asyncio
    async def test_admin_route_no_token(self, sync_client, test_db):
        """Test d'accès à la route admin sans token."""
        response = sync_client.get("/admin")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        json_data = response.json()
        assert json_data["detail"] == "Not authenticated"
