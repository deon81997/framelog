@ECHO OFF
REM GAME.BAT duke|heretic|heretict|rott|quake|blood|flip|flipv|flipb|flipc|flipmix [nofl|fl] [FRAMELOG option, e.g. /3DA] - SC55 (SBEMU + SC-55), FRAMELOG on COM1 (unless nofl), then the game in its
REM attract mode (title demos loop; the rig kills the VM). Games in C:\G\<name>.
C:
CD \NUKEDSB
CALL SETUP C > NUL
CALL C:\SC55\SC55.BAT > C:\SBOUT.TXT
MEM /C > C:\MEM.TXT
IF NOT "%2"=="nofl" C:\FRAMELOG.EXE %3 > C:\FLOUT.TXT
C:
IF EXIST C:\G\%1\NUL CD \G\%1
IF "%1"=="duke" DUKE3D.EXE
IF "%1"=="heretic" HERETIC.EXE
IF "%1"=="heretict" CD \G\HERETIC
IF "%1"=="heretict" HERETIC.EXE -timedemo demo1 > C:\GOUT.TXT
IF "%1"=="heretict" C:\FRAMELOG.EXE /STATUS >> C:\GOUT.TXT
IF "%1"=="heretict" C:\FRAMELOG.EXE /STATUS
IF "%1"=="rott" ROTT.EXE
IF "%1"=="quake" CD \G\QUAKE
IF "%1"=="quake" QUAKE.EXE -nosound -nocdaudio -condebug +vid_mode 0 +timedemo demo1
IF "%1"=="blood" CD \G\BLOOD
IF "%1"=="blood" BLOOD.EXE
IF "%1"=="flip" C:\FLIP.EXE 40 70 10 M
IF "%1"=="flipv" C:\FLIP.EXE 40 35 10 MV
IF "%1"=="flipb" C:\FLIP.EXE 40 70 10 MB
IF "%1"=="flipmix" C:\FLIP.EXE 15 70 10 MB
IF "%1"=="flipmix" C:\FLIP.EXE 15 70 10 M
IF "%1"=="flipw" C:\FLIP.EXE 40 35 10 V
IF "%1"=="flipc" C:\FLIP.EXE 40 35 10 C
IF "%1"=="flipc" C:\FRAMELOG.EXE /STATUS > C:\FLST.TXT
IF "%1"=="flipcab" GOTO CAB
IF "%1"=="watchtst" CALL C:\FRAMELOG\WATCHTST.BAT
IF "%1"=="cards1" CALL C:\FRAMELOG\CARDS1.BAT C:\G\DUKE C:\FRAMELOG
IF "%1"=="flipw" C:\FRAMELOG.EXE /STATUS > C:\FLST.TXT
IF "%1"=="flipv" C:\FRAMELOG.EXE /STATUS > C:\FLST.TXT
IF "%1"=="flip" C:\FRAMELOG.EXE /STATUS > C:\FLST.TXT
IF "%1"=="flipb" C:\FRAMELOG.EXE /STATUS > C:\FLST.TXT
IF "%1"=="flipmix" C:\FRAMELOG.EXE /STATUS > C:\FLST.TXT
ECHO DONE FAIL game exited >> C:\RESULT.LOG
:CAB
REM flipcab: FRAMELOG /WATCH cost, FLIP C spare loops watched / unwatched (FLWCTL OFF) alternating x3
C:\FLIP.EXE 20 35 10 C >> C:\GOUT.TXT
C:\FLWCTL.EXE OFF >> C:\GOUT.TXT
C:\FLIP.EXE 20 35 10 C >> C:\GOUT.TXT
C:\FLIP.EXE 20 35 10 C >> C:\GOUT.TXT
C:\FLWCTL.EXE OFF >> C:\GOUT.TXT
C:\FLIP.EXE 20 35 10 C >> C:\GOUT.TXT
C:\FLIP.EXE 20 35 10 C >> C:\GOUT.TXT
C:\FLWCTL.EXE OFF >> C:\GOUT.TXT
C:\FLIP.EXE 20 35 10 C >> C:\GOUT.TXT
C:\FLWCTL.EXE STAT >> C:\GOUT.TXT
ECHO DONE FAIL game exited >> C:\RESULT.LOG
