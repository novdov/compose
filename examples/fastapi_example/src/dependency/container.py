import pendulum
import pymongo
from dishka import Provider, Scope, make_async_container, provide
from pymongo.database import Database

import compose
from src.user.dependency import UserProvider


class InfraProvider(Provider):
    scope = Scope.APP

    @provide
    def mongo_client(self) -> pymongo.MongoClient:
        return pymongo.MongoClient(
            host="mongodb://db:27017/?replicaSet=rs0",
            tz_aware=True,
            tzinfo=pendulum.UTC,
        )

    @provide
    def database(self, client: pymongo.MongoClient) -> Database:
        return client.get_database("compose-example")

    @provide(scope=Scope.REQUEST)
    def uow(self, client: pymongo.MongoClient) -> compose.uow.MongoUnitOfWork:
        return compose.uow.MongoUnitOfWork(client.start_session)


container = make_async_container(InfraProvider(), UserProvider())
