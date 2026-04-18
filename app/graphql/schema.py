"""Schema GraphQL principal."""

import strawberry
from strawberry.fastapi import GraphQLRouter

from app.graphql.query import Query
from app.graphql.mutation import Mutation

schema = strawberry.Schema(query=Query, mutation=Mutation)

graphql_router = GraphQLRouter(
    schema,
    graphiql=True,   # Playground en /graphql
)
