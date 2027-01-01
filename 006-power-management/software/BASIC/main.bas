REM CVM Studio thermometer. Set fahrenheit or eco to 0 to disable.
REM The C driver handles the I2C transaction and verifies its checksum.
FUNCTION main()
    fahrenheit = 1
    eco = 1
    delay = 2000
    DELAY_MS 100
    status = GFX_BEGIN(CVM_OLED_ADDRESS)
    IF status = 0 THEN
        status = panel_level(CVM_OLED_ADDRESS, 127)
    END IF
    IF status <> 0 THEN
        PRINT GFX_ERROR(status)
        RETURN status
    END IF
    count = 0
    WHILE 1
        status = measure()
        IF status <> 0 THEN
            PRINT "AHT30 error"
            PRINT status
            RETURN status
        END IF
        t = tenths_c()
        rh = tenths_rh()
        unit$ = " C"
        IF fahrenheit THEN
            IF t < 0 THEN
                t = 320 + (t * 9 - 2) / 5
            ELSE
                t = 320 + (t * 9 + 2) / 5
            END IF
            unit$ = " F"
        END IF
        IF count < 6 THEN
            count = count + 1
            IF count = 6 AND eco THEN
                status = panel_level(CVM_OLED_ADDRESS, 16)
                IF status <> 0 THEN
                    RETURN status
                END IF
                delay = 10000
            END IF
        END IF
        sign$ = ""
        IF t < 0 THEN
            sign$ = "-"
            t = -t
        END IF
        temp$ = sign$ + STR$(t / 10) + "." + STR$(t MOD 10) + unit$
        humid$ = STR$(rh / 10) + "." + STR$(rh MOD 10) + " % RH"
        PRINT temp$
        PRINT humid$
        errors = GFX_CLEAR()
        errors = errors + GFX_TEXT(34, 2, "CVM Studio", 1, GFX_ON)
        errors = errors + GFX_LINE(3, 12, 124, 12, GFX_ON)
        errors = errors + GFX_TEXT(4, 18, temp$, 2, GFX_ON)
        errors = errors + GFX_TEXT(4, 41, humid$, 2, GFX_ON)
        IF errors <> 0 THEN
            RETURN CVM_I2C_RANGE
        END IF
        status = GFX_SHOW()
        IF status <> 0 THEN
            PRINT GFX_ERROR(status)
            RETURN status
        END IF
        DELAY_MS delay
    WEND
    RETURN 0
END FUNCTION
