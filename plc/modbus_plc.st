PROGRAM modbus_plc
  VAR
    form AT %MW0 : INT;
    svar AT %MW1 : INT;
    er_trekant AT %QX0.0 : BOOL;
  END_VAR

  IF form = 1 THEN
      svar := 11;
  ELSIF form = 2 THEN
      svar := 21;
  ELSIF form = 3 THEN
      svar := 31;
  ELSE
      svar := 0;
  END_IF;

  er_trekant := (form = 2);
END_PROGRAM


CONFIGURATION Config0

  RESOURCE Res0 ON PLC
    TASK task0(INTERVAL := T#20ms,PRIORITY := 0);
    PROGRAM instance0 WITH task0 : modbus_plc;
  END_RESOURCE
END_CONFIGURATION
