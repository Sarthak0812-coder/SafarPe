# Generated manually to support the local SQLite development database.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('safarPee', '0002_otp'),
    ]

    operations = [
        migrations.RunSQL(
            sql=[
                """
                CREATE TABLE IF NOT EXISTS tourist (
                    userid INTEGER PRIMARY KEY AUTOINCREMENT,
                    name varchar(45),
                    email varchar(45) NOT NULL UNIQUE,
                    upiid varchar(45) NOT NULL UNIQUE,
                    password varchar(45) NOT NULL UNIQUE,
                    contact varchar(45) UNIQUE,
                    wallet REAL NOT NULL DEFAULT 0
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS grp (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    grpid varchar(45) NOT NULL,
                    grpname varchar(100),
                    userid INTEGER NOT NULL,
                    admin INTEGER NOT NULL DEFAULT 0,
                    balance REAL NOT NULL DEFAULT 0,
                    indiexp REAL NOT NULL DEFAULT 0,
                    totalexp REAL NOT NULL DEFAULT 0,
                    UNIQUE(grpid, userid)
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS amt_desc (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT,
                    time datetime,
                    userid INTEGER,
                    amount REAL,
                    grpid varchar(45),
                    names TEXT
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS payment (
                    payid INTEGER PRIMARY KEY AUTOINCREMENT,
                    fromUserId INTEGER NOT NULL,
                    toUserId INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    grpid varchar(45)
                )
                """,
            ],
            reverse_sql=[
                "DROP TABLE IF EXISTS payment",
                "DROP TABLE IF EXISTS amt_desc",
                "DROP TABLE IF EXISTS grp",
                "DROP TABLE IF EXISTS tourist",
            ],
        )
    ]
