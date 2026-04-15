
import pandas as pd
import os
import shutil

def generate_sql(df):
    tables = []
    for (mg, tab), g in df.groupby(["Meas Group", "Tablename"]):
        cols = []
        for _, row in g.iterrows():
            col = str(row["Parsed File Header"]).strip()
            dtype = str(row["DB Type"]).strip()
            if col.isdigit():
                col = f'"{col}"'
            cols.append(f"{col} {dtype}")
        sql = f"CREATE TABLE {tab} (\n  " + ",\n  ".join(cols) + "\n);"
        tables.append((tab, sql))
    return tables

def generate_ini(interface_name: str) -> str:
    interface_name = interface_name.strip().upper()

    templates = {
        "I_ERICSSON_UTRAN": f"""DirFrom=/opt/IOSS/PM/Interfaces/{interface_name}/ftp/out/
DirTo=/opt/IOSS/PM/Interfaces/{interface_name}/parser/out/
DirBackup=/data1/IOSS/PM/Interfaces/backup/{interface_name}/parser/
LogFile=/opt/IOSS/PM/Logs/{interface_name}/parser/YYYYMMDD_{interface_name}.log
PidFile=/opt/IOSS/PM/Pids/{interface_name}/parser/{interface_name}.pid
DirTemp=/opt/IOSS/PM/Interfaces/{interface_name}/parser/temp/
DirError=/opt/IOSS/PM/Interfaces/{interface_name}/parser/error

EnableLog=1
EnableBackup=1

[MEAS]
GsmRelation=REG,RNC,RncFunction,UtranCell,GsmRelation|KEYS=REG,RNC,UtranCell,GsmRelation

[HEADER]
GsmRelation=PMATTLBHOSPEECH,PMFAILLBHOSPEECHNOTPHYCHFAIL,PMFAILLBHOSPEECHPHYCHFAILRETURN,PMFAILLBHOSPEECHUEREJECT,PMNOATTOUTIRATHOMULTI,PMNOATTOUTIRATHOSPEECH,PMNOATTOUTSBHOSPEECH,PMNOFAILOUTIRATHOSPEECHRETURNOLDCHNOTPHYCHFAIL,PMNOFAILOUTIRATHOSPEECHRETURNOLDCHPHYCHFAIL,PMNOFAILOUTIRATHOSPEECHUEREJECTION,PMNOOUTIRATCCATT,PMNOOUTIRATCCSUCCESS,PMNOSUCCESSOUTIRATHOMULTI,PMNOSUCCESSOUTIRATHOSPEECH,PMNOSUCCESSOUTSBHOSPEECH,PMSUCCLBHOSPEECH,PMNOFAILOUTSBHOSPEECHRETURNOLDCHNOTPHYCHFAILN,PMNOFAILOUTSBHOSPEECHRETURNOLDCHPHYCHFAIL,PMNOFAILOUTSBHOSPEECHUEREJECTION
Hsdsch=PMHSDOWNTIMEAUTO,PMHSDOWNTIMEMAN,PMSAMPLESHSDLRLCTOTPACKETTHP,PMSAMPLESHSDLRLCUSERPACKETTHP,PMSUMHSDLRLCTOTPACKETTHP,PMSUMHSDLRLCUSERPACKETTHP,PMSUMHSFACHRLCUSERPACKETTHP,PMSUMHSFACHRLCTOTPACKETTHP,PMSAMPLESHSFACHRLCUSERPACKETTHP,PMSAMPLESHSFACHRLCTOTPACKETTHP

[Split_counters]
Carrier pmTransmittedCarrierPower       54      0
Carrier pmTransmittedCarrierPowerW      100     0
Carrier pmAverageRssi   65      0
Carrier pmAverageRssiHigh       142     0
EDchResources   pmOwnUuLoad     51      0       2
EDchResources   pmLDch  50      0
EDchResources   pmLEDchTot      50      0
EDchResources   pmNoiseFloor    56      0       2

#0-Файлы удаляются
#1-Файлы переносятся в папку DirBackup
#2-файлы остаются в исходной папке

ZIP_com=/usr/bin/gzip
ZIP_ext=.gz
EnableBadNE=1

InputFileMask=.*.xml.*
Exclusion=ManagedElement
TZ_Mask=A\\d{{8}}\\.\\d{{4}}(.)(\\d{{2}})(\\d{{2}})\\-

IncludeSubDirectories=1

[BRANCH_ID]
0010=01,02,16,23,54,61,66,77,78
0020=00,31,32,33,36,37,40,44,46,48,57,62,67,68,69,71,76
0030=05,06,07,08,09,10,11,15,26,29,34,35,39,51,53,60,63,64,83,90,95
0040=12,13,18,21,43,45,52,56,58,59,72,73,74,86,89

MEASGROUPS=GsmRelation,Hsdsch,IurLink,UtranRelation
""",

        "I_NSN_LTE": f"""DirFrom=/opt/IOSS/PM/Interfaces/{interface_name}/ftp/out/
DirTemp=/opt/IOSS/PM/Interfaces/{interface_name}/parser/temp/
DirError=/opt/IOSS/PM/Interfaces/{interface_name}/parser/error/
DirBackup=/data1/IOSS/PM/Interfaces/backup/{interface_name}/parser/
LogFile=/opt/IOSS/PM/Logs/{interface_name}/parser/YYYYMMDD_NSN_LTE.log
PidFile=/opt/IOSS/PM/Pids/{interface_name}/parser/NSN_LTE.pid

DirDic=/opt/IOSS/PM/Interfaces/{interface_name}/parser/dic/

CounterFile=/opt/IOSS/PM/Interfaces/{interface_name}/parser/ini/Performance_Counter_List.ini;DirTo=/opt/IOSS/PM/Interfaces/{interface_name}/parser/out/232_8/

MAXDATE=3
MINDATE=5

EnableLog=1
EnableBackup=1

ZIP_com=/usr/bin/gzip
ZIP_ext=.gz

InputFileMask=.*\\.xml

IncludeSubDirectories=1

GRAN=15

[BRANCH_ID]
0010=01,02,16,23,54,61,66,77,78
0020=00,31,32,33,36,37,40,44,46,48,57,62,67,68,69,71,76
0030=05,06,07,08,09,10,11,15,26,29,34,35,39,51,53,60,63,64,83,90,95
0040=12,13,18,21,43,45,52,56,58,59,72,73,74,86,89
0050=03,04,14,17,19,22,24,25,27,28,38,41,42,49,55,65,70,75,79,84,87,88

[OBJECT]
LTE_RRC=MRBTS,LNBTS,LNCEL,MCC,MNC; MASK=PLMN-PLMN\\/MRBTS-(\\d+)\\/LNBTS-(\\d+)\\/LNCEL-(\\d+),MCCMNC=PLMN-PLMN\\/MCC-(\\d+)\\/MNC-(\\d+); KEY=MRBTS,LNBTS,LNCEL
LTE_Intra_eNB_HO=MRBTS,LNBTS,LNCEL,MCC,MNC; MASK=PLMN-PLMN\\/MRBTS-(\\d+)\\/LNBTS-(\\d+)\\/LNCEL-(\\d+),MCCMNC=PLMN-PLMN\\/MCC-(\\d+)\\/MNC-(\\d+); KEY=MRBTS,LNBTS,LNCEL
LTE_Pwr_and_Qual_DL=MRBTS,LNBTS,LNCEL,MCC,MNC; MASK=PLMN-PLMN\\/MRBTS-(\\d+)\\/LNBTS-(\\d+)\\/LNCEL-(\\d+),MCCMNC=PLMN-PLMN\\/MCC-(\\d+)\\/MNC-(\\d+); KEY=MRBTS,LNBTS,LNCEL
""",

        "I_HUAWEI_PSCORE": f"""DirTo=/opt/IOSS/PM/Interfaces/{interface_name}/parser/out/
DirFrom=/opt/IOSS/PM/Interfaces/{interface_name}/ftp/out/
DirBackup=/opt/IOSS/PM/Interfaces/{interface_name}/parser/backup/
DirError=/opt/IOSS/PM/Interfaces/{interface_name}/parser/error/
DirTemp=/opt/IOSS/PM/Interfaces/{interface_name}/parser/temp/
PidFile=/opt/IOSS/PM/Pids/{interface_name}/parser/HUAWEI_PSCORE_Parser.pid
LogFile=/opt/IOSS/PM/Logs/{interface_name}/parser/YYYYMMDD_HUAWEI_PSCore_Parser.log
EnableLog=2

DirDictRegion=/opt/IOSS/PM/Interfaces/{interface_name}/parser/region/

InputFileMask=.+?_(\\d+).+$
EnableBackup=0
EnableBackupRegion=2
DatetimeMask=%Y-%m-%d %H:%M

Separator=,
HeaderString=2

[BRANCH_ID]
0010=01,02,16,23,54,61,66,77,78
0020=00,31,32,33,36,37,40,44,46,48,57,62,67,68,69,71,76
0030=05,06,07,08,09,10,11,15,26,29,34,35,39,51,53,60,63,64,83,90,95
0040=12,13,18,21,43,45,52,56,58,59,72,73,74,86,89
0050=03,04,14,17,19,22,24,25,27,28,38,41,42,49,55,65,70,75,79,84,87,88
[END_BRANCH_ID]

[OBJECT]
134221235 KEY=NE,APN ;ALL=NE,APN
134221237 KEY=NE,APN ;ALL=NE,APN
134221244 KEY=NE,APN ;ALL=NE,APN
136314881 KEY=NE,APN ;ALL=NE,APN
138412033 KEY=NE,APN ;ALL=NE,APN
142606341 KEY=NE,APN ;ALL=NE,APN
142606343 KEY=NE,APN ;ALL=NE,APN
1914306762 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306905 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306906 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306907 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306909 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306910 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306911 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306949 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1914306952 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1929455394 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1929455396 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1929455397 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
1929455398 KEY=NE,APN ;ALL=NE,APN,OMCAGENTID
134221229 KEY=NE ;ALL=NE,UGW
136314880 KEY=NE ;ALL=NE,UGW
138412032 KEY=NE ;ALL=NE,UGW
138412034 KEY=NE ;ALL=NE,UGW
138412060 KEY=NE ;ALL=NE,UGW
1907953689 KEY=NE,RU NAME ;ALL=NE,OMCAGENTID,RU NAME
[END_OBJECT]

[HEADER]
136314880=GTP based S5/S8 (SGW) downlink user traffic peak throughput in KB/s;GTP based S5/S8 (SGW) incoming user traffic peak throughput;GTP based S5/S8 (SGW) outgoing user traffic peak throughput;GTP based S5/S8 (SGW) uplink user traffic peak throughput in KB/s;S1-U downlink user traffic in KB;S1-U downlink user traffic in packets
136314881=GTP based S5/S8 (SGW) downlink user traffic in MB (APN);GTP based S5/S8 (SGW) incoming user traffic peak throughput (APN);GTP based S5/S8 (SGW) outgoing user traffic peak throughput (APN);GTP based S5/S8 (SGW) uplink user traffic in MB (APN);SGW incoming downlink user traffic in KB (APN)
[END_HEADER]
"""
    }

    if interface_name in templates:
        return templates[interface_name]

    return f"""DirFrom=/opt/IOSS/PM/Interfaces/{interface_name}/ftp/out/
DirTo=/opt/IOSS/PM/Interfaces/{interface_name}/parser/out/
DirBackup=/data1/IOSS/PM/Interfaces/backup/{interface_name}/parser/
DirError=/opt/IOSS/PM/Interfaces/{interface_name}/parser/error/
DirTemp=/opt/IOSS/PM/Interfaces/{interface_name}/parser/temp/
PidFile=/opt/IOSS/PM/Pids/{interface_name}/parser/{interface_name}.pid
LogFile=/opt/IOSS/PM/Logs/{interface_name}/parser/YYYYMMDD_{interface_name}.log

EnableLog=1
EnableBackup=1
ZIP_com=/usr/bin/gzip
ZIP_ext=.gz
IncludeSubDirectories=1
"""

def export_project(df, excel_path, interface_name, out_dir="output"):
    import os
    import shutil

    os.makedirs(out_dir, exist_ok=True)

    sql_tables = generate_sql(df)
    tablename = str(df["Tablename"].dropna().iloc[0]) if not df.empty else "UNKNOWN_TABLE"

    iface_dir = os.path.join(out_dir, interface_name)
    os.makedirs(iface_dir, exist_ok=True)

    sql_dir = os.path.join(iface_dir, "sql")
    os.makedirs(sql_dir, exist_ok=True)

    for table_name, sql in sql_tables:
        with open(os.path.join(sql_dir, f"{table_name}.sql"), "w", encoding="utf-8") as f:
            f.write(sql)

    ini = generate_ini(interface_name)
    with open(os.path.join(iface_dir, "ini_create.ini"), "w", encoding="utf-8") as f:
        f.write(ini)

    shutil.copy(excel_path, os.path.join(iface_dir, "model.xlsx"))