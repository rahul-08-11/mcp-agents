# app/tools/postgresql/service.py

from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.database.models import UserPlugin, User
from app.utils.crypto import encrypt_password
import psycopg2
from app.config.logger import get_logger
from datetime import datetime

pg_logger = get_logger("postgresql")

class PostgresqlPluginService:
    _PLUGIN_NAME = "postgresql"
    def __init__(self, db: Session):
        self.db = db
        self.logger = pg_logger

    def fetch_tool_connections(self, user_id: int):
        self.logger.info(f"Fetching PostgreSQL connections for user {user_id}")
        user = self.db.query(User).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        connections = self.db.query(UserPlugin).filter(
            UserPlugin.user_id == user_id,
            UserPlugin.plugin_name == self._PLUGIN_NAME
        ).all()

        if not connections:
            raise HTTPException(status_code=404, detail="No PostgreSQL connections found")

        return [
            {
                "id": str(conn.id),
                "connection_id": conn.connection_id,
                "connection_name": conn.connection_name,
                "metadata": conn.plugin_metadata or {},
                "credentials": conn.credentials
            }
            for conn in connections
        ]

    def create_tool_connection(self, user_id: int, payload: dict):
        self.logger.info(f"Creating PostgreSQL connection for user {user_id}")

        try:
            # Test connection
            conn = psycopg2.connect(
                host=payload["db_host"],
                port=payload["db_port"],
                database=payload["db_name"],
                user=payload["db_user"],
                password=payload["db_password"],
                sslmode=payload.get("ssl_mode", "prefer")
            )
            conn.close()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Connection test failed: {str(e)}")

        encrypted_password = encrypt_password(payload["db_password"])
        
        # Create unique connection ID
        account_id = f"{payload['db_host']}_{payload['db_port']}_{payload['db_name']}_{payload['db_user']}"

        new_conn = UserPlugin(
            user_id=user_id,
            plugin_name="postgresql",
            auth_type="database",
            account_id=account_id,
            account_name=payload["db_name"],
            credentials={
                "db_host": payload["db_host"],
                "db_port": payload["db_port"],
                "db_name": payload["db_name"],
                "db_user": payload["db_user"],
                "db_password": encrypted_password,
                "ssl_mode": payload.get("ssl_mode", "prefer")
            },
        )
        self.db.add(new_conn)
        self.db.commit()

        return {"message": "PostgreSQL connection created successfully"}

    def delete_tool_connection(self, user_id: int, conn_id: str):
        conn = self.db.query(UserPlugin).filter(
            UserPlugin.connection_id == conn_id,
            UserPlugin.user_id == user_id,
            UserPlugin.plugin_name == "postgresql"
        ).first()

        if not conn:
            raise HTTPException(status_code=404, detail="Connection not found")

        self.db.delete(conn)
        self.db.commit()

        return {"message": "PostgreSQL connection deleted successfully"}

