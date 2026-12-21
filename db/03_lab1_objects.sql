-- Об'єкти БД, створені в лабораторній роботі №1 (та ПЗ №3), без змін логіки.
-- CREATE OR ALTER дозволяє накладати скрипт на наявну БД lb1 повторно.

CREATE OR ALTER PROCEDURE [dbo].[uspUpdatePlayerBestWeapon] @player_id BIGINT AS
BEGIN
    DECLARE @best_weapon VARCHAR(32);
    IF NOT EXISTS (SELECT id FROM [dbo].[player] WHERE id=@player_id)
        THROW 50069, 'Specified player doesnt exist', 1;

    WITH total_weapon_stats (weapon, damage_dealt) AS (
        SELECT pwp.weapon, SUM(pwp.damage_dealt) as total_damage_dealt
        FROM [dbo].[participant_weapon_participant] pwp
        WHERE shooter_id IN (
            SELECT id FROM [dbo].[participant] p WHERE p.player_id=@player_id
        )
        GROUP BY pwp.weapon
    )
    SELECT TOP 1 @best_weapon=weapon
    FROM total_weapon_stats
    ORDER BY damage_dealt DESC;

    IF(@best_weapon IS NULL)
        THROW 80085, 'Specified player doesnt have a best weapon, somehow. No rounds played, maybe?', 1;

    UPDATE [dbo].[player] SET best_weapon=@best_weapon WHERE id=@player_id;
END
GO

-- Скалярна функція: найкращий раунд гравця (або -1).
CREATE OR ALTER FUNCTION [dbo].[ufnGetPlayerBestRoundId] (@player_id BIGINT)
RETURNS BIGINT
AS
BEGIN
    DECLARE @best_round_id BIGINT;

    SELECT TOP 1 @best_round_id=sq.round_id FROM (
        SELECT r.id as round_id,
        COUNT(f.id) as participant_frag_count
        FROM [dbo].[round] r
        LEFT JOIN [dbo].[frag] f
        ON r.id=f.round_id
        AND f.killer_id IN (
            SELECT p.id FROM [dbo].[participant] p WHERE player_id=@player_id
        )
        WHERE r.id IN (
            SELECT p.round_id FROM [dbo].[participant] p WHERE player_id=@player_id
        )
        GROUP BY r.id
        UNION SELECT -1, -1
    ) sq
    ORDER BY participant_frag_count DESC;

    RETURN @best_round_id;
END
GO

-- Таблична функція №1: гравці певного раунду.
CREATE OR ALTER FUNCTION [dbo].[ufnGetPlayersOfRound] (@round_id BIGINT)
RETURNS TABLE
AS RETURN
(
    SELECT *
    FROM [dbo].[player] p
    WHERE p.id IN (
        SELECT pp.player_id FROM [dbo].[participant] pp WHERE pp.round_id=@round_id
    )
)
GO

-- Таблична функція №2: кількість фрагів кожного учасника раунду.
CREATE OR ALTER FUNCTION [dbo].[ufnGetParticipantFragCountOfRound] (@round_id BIGINT)
RETURNS TABLE
AS RETURN
(
    SELECT pp.id, COUNT(f.id) AS frag_count
    FROM [dbo].[participant] pp
    LEFT JOIN [dbo].[frag] f ON pp.id=f.killer_id
    WHERE pp.round_id=@round_id
    GROUP BY pp.id
)
GO

-- Таблична функція №3: гравці раунду та їх кількість фрагів (аналог
-- «підрахувати кількість товарів у заданому відділі»).
CREATE OR ALTER FUNCTION [dbo].[ufnGetPlayerFragCountOfRound] (@round_id BIGINT)
RETURNS TABLE
AS RETURN
(
    SELECT p.*, pfc.id as participant_id, frag_count
    FROM [dbo].[player] p
    INNER JOIN [dbo].[participant] pp ON pp.player_id=p.id
    RIGHT JOIN [dbo].[ufnGetParticipantFragCountOfRound](@round_id) pfc
    ON pfc.id=pp.id
)
GO

-- Таблична функція з ПЗ №3 (з курсором): фраги кожного другого учасника раунду.
CREATE OR ALTER FUNCTION [dbo].[ufnGetEverySecondParticipantFragsOfRound](@round_id BIGINT)
RETURNS @results TABLE
(
    [id] BIGINT NOT NULL,
    [round_id] BIGINT NOT NULL,
    [killer_id] BIGINT NULL,
    [victim_id] BIGINT NOT NULL,
    [weapon] VARCHAR(32) NOT NULL,
    [time] DATETIME NOT NULL
)
AS BEGIN
    DECLARE @participants_id TABLE([id] BIGINT);
    DECLARE @participant_id BIGINT;
    DECLARE @row_num INT;
    DECLARE @fetch_status INT;

    DECLARE participants_cursor CURSOR LOCAL FAST_FORWARD
    FOR
        SELECT p.id FROM [dbo].[participant] p WHERE p.round_id=@round_id;

    OPEN participants_cursor;
    FETCH NEXT FROM participants_cursor INTO @participant_id;
    SET @row_num = 0;
    SET @fetch_status = @@FETCH_STATUS;

    WHILE @fetch_status = 0
    BEGIN
        IF @row_num % 2 = 0
            INSERT INTO @participants_id ([id]) VALUES (@participant_id);

        FETCH NEXT FROM participants_cursor INTO @participant_id;
        SET @row_num = @row_num + 1;
        SET @fetch_status = @@FETCH_STATUS;
    END

    CLOSE participants_cursor;
    DEALLOCATE participants_cursor;

    INSERT INTO @results
    SELECT * FROM [dbo].[frag] f
    WHERE f.killer_id IN (SELECT * FROM @participants_id);

    RETURN
END
GO

PRINT 'Lab 1 / PZ 3 objects applied.';
GO
