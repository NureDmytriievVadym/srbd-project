-- Схема БД з попередніх лабораторних/практичних робіт (ЛБ 1, ПЗ 3, ЛБ 2, ПЗ 4).
-- Ідемпотентно: існуючі таблиці не змінюються і не видаляються.
-- Сумісно з MS SQL Server 2022 (dbo).

IF OBJECT_ID('dbo.player', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[player] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [name] [nvarchar](64) NOT NULL UNIQUE,
        [best_weapon] [varchar](32) NULL,
        [created_at] [datetime] NOT NULL DEFAULT GETDATE()
    );
END;
GO

IF OBJECT_ID('dbo.game_server', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[game_server] (
        [id] [int] PRIMARY KEY IDENTITY(1,1),
        [api_key_hash] [varchar](128) NULL,
        [name] [nvarchar](64) NOT NULL,
        [address] [varchar](64) NOT NULL,
        [owner_id] [bigint] NULL,
        [is_verified] [bit] NOT NULL DEFAULT 0,
        [created_at] [datetime] NOT NULL DEFAULT GETDATE(),
        FOREIGN KEY ([owner_id]) REFERENCES [dbo].[player] ON DELETE SET NULL
    );
END;
GO

IF OBJECT_ID('dbo.match', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[match] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [game_map] [varchar](64) NOT NULL,
        [gamemode] [varchar](16) NOT NULL,
        [game_server_id] [int] NOT NULL,
        [game_version] [varchar](32) NOT NULL,
        [start_time] [datetime] NOT NULL DEFAULT GETDATE(),
        [end_time] [datetime] NULL,
        FOREIGN KEY ([game_server_id]) REFERENCES [dbo].[game_server] ON DELETE NO ACTION
    );
END;
GO

IF OBJECT_ID('dbo.round_end_reasons', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[round_end_reasons] (
        [id] [smallint] PRIMARY KEY IDENTITY(1,1),
        [description] [nvarchar](64) NOT NULL,
        [comment] [nvarchar](128) NULL
    );
END;
GO

IF OBJECT_ID('dbo.round', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[round] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [match_id] [bigint] NOT NULL,
        [start_time] [datetime] NOT NULL DEFAULT GETDATE(),
        [end_time] [datetime] NULL,
        [round_end_reason] [smallint] NULL,
        [winner_team] [varchar](16) NULL,
        FOREIGN KEY ([match_id]) REFERENCES [dbo].[match] ON DELETE NO ACTION,
        FOREIGN KEY ([round_end_reason]) REFERENCES [dbo].[round_end_reasons] ON DELETE NO ACTION
    );
END;
GO

IF OBJECT_ID('dbo.participant', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[participant] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [player_id] [bigint] NULL,
        [round_id] [bigint] NOT NULL,
        [score] [smallint] NOT NULL DEFAULT 0,
        [ingame_time_seconds] [int] NOT NULL DEFAULT 0,
        [team] [varchar](16) NOT NULL,
        [is_winner] [bit] NULL,
        FOREIGN KEY ([player_id]) REFERENCES [dbo].[player] ON DELETE SET NULL,
        FOREIGN KEY ([round_id]) REFERENCES [dbo].[round] ON DELETE CASCADE,
        CHECK ([ingame_time_seconds] >= 0),
        UNIQUE ([id], [round_id])
    );
END;
GO

IF OBJECT_ID('dbo.participant_weapon', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[participant_weapon] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [round_id] [bigint] NOT NULL,
        [participant_id] [bigint] NOT NULL,
        [weapon] [varchar](32) NOT NULL,
        [shots] [bigint] NOT NULL DEFAULT 0,
        [hits] [bigint] NOT NULL DEFAULT 0,
        FOREIGN KEY ([participant_id], [round_id])
            REFERENCES [dbo].[participant]([id], [round_id]) ON DELETE CASCADE,
        UNIQUE ([participant_id], [weapon]),
        CHECK ([shots] >= 0),
        CHECK ([hits] >= 0)
    );
END;
GO

IF OBJECT_ID('dbo.participant_weapon_participant', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[participant_weapon_participant] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [round_id] [bigint] NOT NULL,
        [shooter_id] [bigint] NULL,
        [weapon] [varchar](32) NOT NULL,
        [victim_id] [bigint] NOT NULL,
        [hits] [bigint] NOT NULL DEFAULT 0,
        [damage_dealt] [bigint] NOT NULL DEFAULT 0,
        FOREIGN KEY ([shooter_id], [round_id])
            REFERENCES [dbo].[participant]([id], [round_id]) ON DELETE NO ACTION,
        FOREIGN KEY ([victim_id], [round_id])
            REFERENCES [dbo].[participant]([id], [round_id]) ON DELETE CASCADE,
        UNIQUE ([shooter_id], [weapon], [victim_id]),
        CHECK ([hits] >= 0)
    );
END;
GO

IF OBJECT_ID('dbo.frag', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[frag] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [round_id] [bigint] NOT NULL,
        [killer_id] [bigint] NULL,
        [victim_id] [bigint] NOT NULL,
        [weapon] [varchar](32) NOT NULL,
        [time] [datetime] NOT NULL DEFAULT GETDATE(),
        FOREIGN KEY ([killer_id], [round_id])
            REFERENCES [dbo].[participant]([id], [round_id]) ON DELETE NO ACTION,
        FOREIGN KEY ([victim_id], [round_id])
            REFERENCES [dbo].[participant]([id], [round_id]) ON DELETE CASCADE
    );
END;
GO

-- Таблиця-копія з ЛБ №2 (тригер копіювання кожного другого видаленого фрагу).
IF OBJECT_ID('dbo.frag_copy', 'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[frag_copy] (
        [id] [bigint] PRIMARY KEY IDENTITY(1,1),
        [round_id] [bigint] NOT NULL,
        [killer_player_id] [bigint] NULL,
        [victim_player_id] [bigint] NOT NULL,
        [weapon] [varchar](32) NOT NULL,
        [seconds_since_round_started] [float] NOT NULL
    );
END;
GO
