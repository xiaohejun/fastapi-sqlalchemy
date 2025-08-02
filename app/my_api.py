from dependency_injector.wiring import Provide, inject
from requests import get
from app.depends_containers import DependsContainer
from app.database import Database
from app.models import User
from app.repositories import UserRepository
from app.services import UserService

# @inject
# def get_db_session(
#     db: Database = Provide[Container.db],
# ):
#     print("get_db_session called")
#     print(f"========= id{id(db)}")
#     """获取数据库会话"""
#     """数据库会话依赖项，管理整个请求的事务生命周期"""
#     with db.session() as session:
#         yield session

# @inject
# def get_service():
#     return UserService(UserRepository(next(get_db_session())))

@inject
def main(
    db: Database = Provide[DependsContainer.db],
):
    # user_repository
    print("Main function called")
    print(f"Database ID: {id(db)}")
    with db.scope_session() as session:
        user_repo = UserRepository(session)
        user_service = UserService(user_repo)
        user_service.create_user()
        users = user_service.get_users()
        print("==============================")
        print(f"Users: {users}")

if __name__ == "__main__":
    container = DependsContainer()
    print(f"Container ID: {id(container)}")
    print(f"Database ID: {id(container.db())}")
    container.db().create_database()
    # container.config.api_key.from_env("API_KEY", required=True)
    # container.config.timeout.from_env("TIMEOUT", as_=int, default=5)
    container.wire(modules=[__name__])

    main()