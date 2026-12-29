from enum import Enum
from dataclasses import dataclass, field
import sqlglot
from sqlglot import exp


class Role(str, Enum):
    VIEWER = "viewer"
    ANALYST = "analyst"
    MANAGER = "manager"
    ADMIN = "admin"


@dataclass
class UserContext:
    user_id: str
    role: Role
    allowed_locations: list[str] = field(default_factory=list)


class AuthorizationError(Exception):
    pass


def enforce_authorization(sql: str, ctx: UserContext) -> str:
    tree = sqlglot.parse_one(sql, read="postgres")

    if ctx.role == Role.MANAGER:
        if not ctx.allowed_locations:
            raise AuthorizationError("Manager has no authorized locations")
        scoped_tables = {"current_inventory", "replenishment_data", "location_weekly_projection", "fs_location"}
        for table in tree.find_all(exp.Table):
            table_name = (table.name or "").lower()
            if table_name in scoped_tables:
                alias = table.alias or table.name
                code_column = {
                    "replenishment_data": "rplnsd_whse",
                    "fs_location": "as400_warehouse",
                }.get(table_name, "warehouse_code")
                codes = ", ".join("'" + loc.replace("'", "''") + "'" for loc in ctx.allowed_locations)
                cond = sqlglot.parse_one(f"{alias}.{code_column} IN ({codes})", read="postgres")
                if isinstance(tree, exp.Select):
                    tree = tree.where(cond)

    if ctx.role == Role.VIEWER:
        if isinstance(tree, exp.Select):
            has_agg = any(tree.find(exp.AggFunc) for _ in [0])
            has_group = tree.args.get("group") is not None
            if not (has_agg or has_group):
                raise AuthorizationError(
                    "Viewer role only allows aggregated queries"
                )

    return tree.sql(dialect="postgres")


def can_see_sql(ctx: UserContext) -> bool:
    return ctx.role == Role.ADMIN


def can_see_customers(ctx: UserContext) -> bool:
    return ctx.role == Role.ADMIN
