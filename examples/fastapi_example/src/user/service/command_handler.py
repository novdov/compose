from pymongo.client_session import ClientSession

import compose
from src.user import schema
from src.user.adapter.repository import UserRepository
from src.user.domain import command, model


class AddUserHandler:
    def __init__(self, user_repository: UserRepository, uow: compose.uow.MongoUnitOfWork):
        self.user_repository = user_repository
        self.uow = uow

    @compose.uow.mongo_transactional
    def handle(self, cmd: command.AddUser, session: ClientSession) -> schema.User:
        if (user := self.user_repository.find_by_name(cmd.name, session=session)) is not None:
            raise compose.exceptions.DomainValidationError(f"User {user.name} already exists")

        user = model.User(name=cmd.name, email=cmd.email)
        self.user_repository.add(user, session=session)

        return schema.User.model_validate(user.model_dump(mode="json"))
