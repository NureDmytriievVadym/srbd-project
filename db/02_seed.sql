-- Тестові дані з попередніх робіт. Заповнюється тільки порожня БД;
-- наявні дані користувача не чіпаються.
-- ВАЖЛИВО: весь скрипт — один пакет без GO, бо RETURN завершує лише пакет,
-- а sqlcmd продовжив би виконувати решту INSERT-ів.
IF EXISTS (SELECT 1 FROM [dbo].[player])
BEGIN
    PRINT 'Seed skipped: player table is not empty.';
    RETURN;
END;

SET IDENTITY_INSERT [dbo].[player] ON;
INSERT INTO [dbo].[player] ([id], [name], [best_weapon], [created_at]) VALUES
    (1, N'Alice', NULL, '2026-12-03T17:22:17.600'),
    (2, N'Bob', NULL, '2026-12-03T17:22:17.600'),
    (3, N'Charlie', NULL, '2026-12-03T17:22:17.600'),
    (4, N'Diana', NULL, '2026-12-03T17:22:17.600'),
    (5, N'Ewe', NULL, '2026-12-03T17:22:17.600'),
    (6, N'NeVadym NeDmytriiev', NULL, '2026-12-03T17:41:23.753'),
    (7, N'Super Yevhen Kulyk', NULL, '2026-12-03T17:45:47.107');
SET IDENTITY_INSERT [dbo].[player] OFF;

SET IDENTITY_INSERT [dbo].[round_end_reasons] ON;
INSERT INTO [dbo].[round_end_reasons] ([id], [description], [comment]) VALUES
    (1, N'Bomb exploded', NULL),
    (2, N'CTs eliminated Ts', NULL),
    (3, N'Time expired', NULL);
SET IDENTITY_INSERT [dbo].[round_end_reasons] OFF;

SET IDENTITY_INSERT [dbo].[game_server] ON;
INSERT INTO [dbo].[game_server] ([id], [name], [address], [owner_id], [is_verified]) VALUES
    (1, N'NURE CS2 #1', '127.0.0.1:27015', 1, 1),
    (2, N'NURE CS2 #2', '127.0.0.1:27016', 2, 0);
SET IDENTITY_INSERT [dbo].[game_server] OFF;

SET IDENTITY_INSERT [dbo].[match] ON;
INSERT INTO [dbo].[match] ([id], [game_map], [gamemode], [game_server_id], [game_version], [start_time], [end_time]) VALUES
    (1, 'de_dust2', 'competitive', 1, '1.40.7.3', '2026-09-15T17:55:00.000', '2026-09-15T19:10:00.000'),
    (2, 'de_mirage', 'competitive', 2, '1.40.7.3', '2026-09-15T18:55:00.000', '2026-09-15T19:10:00.000');
SET IDENTITY_INSERT [dbo].[match] OFF;

SET IDENTITY_INSERT [dbo].[round] ON;
INSERT INTO [dbo].[round] ([id], [match_id], [start_time], [end_time], [round_end_reason], [winner_team]) VALUES
    (1, 1, '2026-09-15T18:00:00.000', '2026-09-15T18:03:42.000', 1, 'T'),
    (2, 1, '2026-09-15T18:04:00.000', '2026-09-15T18:07:11.000', 2, 'CT'),
    (3, 2, '2026-09-15T19:00:00.000', '2026-09-15T19:04:28.000', 3, 'CT');
SET IDENTITY_INSERT [dbo].[round] OFF;

SET IDENTITY_INSERT [dbo].[participant] ON;
INSERT INTO [dbo].[participant] ([id], [player_id], [round_id], [score], [ingame_time_seconds], [team], [is_winner]) VALUES
    (1, 1, 1, 8, 222, 'CT', 0),
    (2, 2, 1, 15, 222, 'T', 1),
    (3, 3, 1, 4, 180, 'CT', 0),
    (4, 1, 2, 17, 191, 'CT', 1),
    (5, 4, 2, 5, 191, 'T', 0),
    (6, 2, 2, 11, 191, 'CT', 1),
    (7, 3, 3, 13, 268, 'CT', 1),
    (8, 4, 3, 3, 268, 'T', 0);
SET IDENTITY_INSERT [dbo].[participant] OFF;

INSERT INTO [dbo].[participant_weapon] ([round_id], [participant_id], [weapon], [shots], [hits]) VALUES
    (1, 2, 'AK-47', 30, 8), (1, 2, 'Glock-18', 15, 4),
    (1, 3, 'AWP', 5, 2), (2, 6, 'AK-47', 30, 9),
    (3, 7, 'M4A1-S', 30, 12);

INSERT INTO [dbo].[participant_weapon_participant] ([round_id], [shooter_id], [weapon], [victim_id], [hits], [damage_dealt]) VALUES
    (1, 2, 'AK-47', 1, 4, 87),
    (1, 2, 'Glock-18', 3, 2, 41),
    (1, 3, 'AWP', 2, 1, 100),
    (1, NULL, 'world', 1, 1, 17),
    (2, 4, 'M4A1-S', 5, 5, 112),
    (2, 5, 'Galil AR', 6, 3, 64),
    (2, 6, 'AK-47', 5, 2, 32),
    (3, 7, 'M4A1-S', 8, 6, 128),
    (3, NULL, 'fall', 8, 1, 34);

SET IDENTITY_INSERT [dbo].[frag] ON;
INSERT INTO [dbo].[frag] ([id], [round_id], [killer_id], [victim_id], [weapon], [time]) VALUES
    (1, 1, 2, 3, 'Glock-18', '2026-09-15T18:01:12.000'),
    (2, 1, 3, 2, 'AWP', '2026-09-15T18:02:04.000'),
    (3, 1, 2, 1, 'AK-47', '2026-09-15T18:03:21.000'),
    (4, 2, 4, 5, 'M4A1-S', '2026-09-15T18:05:18.000'),
    (5, 2, 6, 5, 'FAMAS', '2026-09-15T18:06:42.000'),
    (6, 3, 7, 8, 'M4A1-S', '2026-09-15T19:03:55.000'),
    (7, 3, NULL, 7, 'fall', '2026-09-15T19:04:00.000');
SET IDENTITY_INSERT [dbo].[frag] OFF;

PRINT 'Seed applied.';
GO
