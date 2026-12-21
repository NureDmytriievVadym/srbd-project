-- Тригер з лабораторної роботи №2: копіювання кожного другого рядка,
-- що видаляється з frag, до frag_copy.
CREATE OR ALTER TRIGGER [dbo].[frag_DELETE_Copy]
ON [dbo].[frag]
FOR DELETE
AS BEGIN
    DECLARE @row_num INT;
    DECLARE @round_id BIGINT;
    DECLARE @killer_id BIGINT;
    DECLARE @killer_player_id BIGINT;
    DECLARE @victim_id BIGINT;
    DECLARE @victim_player_id BIGINT;
    DECLARE @weapon VARCHAR(32);
    DECLARE @frag_time DATETIME;
    DECLARE @round_start_time DATETIME;
    DECLARE @seconds_since_round_started FLOAT;
    DECLARE frags_cursor CURSOR LOCAL FAST_FORWARD
    FOR
        SELECT [round_id], [killer_id], [victim_id], [weapon], [time]
        FROM deleted
        ORDER BY [id];

    OPEN frags_cursor;
    SET @row_num = 0;
    FETCH NEXT FROM frags_cursor
    INTO @round_id, @killer_id, @victim_id, @weapon, @frag_time;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        IF @row_num % 2 = 1
        BEGIN
            SET @round_start_time = NULL;
            SELECT @round_start_time=[start_time]
            FROM [dbo].[round] WHERE [id]=@round_id;

            SET @killer_player_id=NULL;
            SELECT @killer_player_id=[player_id]
            FROM [dbo].[participant] WHERE [id]=@killer_id;

            SET @victim_player_id=NULL;
            SELECT @victim_player_id=[player_id]
            FROM [dbo].[participant] WHERE [id]=@victim_id;

            SET @seconds_since_round_started=
                DATEDIFF(MILLISECOND, @round_start_time, @frag_time)/1000.00;

            INSERT INTO [dbo].[frag_copy] (
                [round_id], [killer_player_id], [victim_player_id],
                [weapon], [seconds_since_round_started]
            )
            VALUES (
                @round_id, @killer_player_id, @victim_player_id,
                @weapon, @seconds_since_round_started
            );
        END

        FETCH NEXT FROM frags_cursor
        INTO @round_id, @killer_id, @victim_id, @weapon, @frag_time;
        SET @row_num = @row_num + 1;
    END

    CLOSE frags_cursor;
    DEALLOCATE frags_cursor;
END
GO

PRINT 'Lab 2 trigger applied.';
GO
