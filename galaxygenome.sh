#!/bin/sh

echo "can patch quantities of materials and credits"

OLD='40 35 35 35 36 0 20'
NEW=$(printf '50 %.0s' {1..32})
SAVE='GG2_3.sol'

CREDTYPE='uint32'
TYPE='uint8'
echo python ./findseq.py ~/GG2_saves_backup/$SAVE --startsWith $OLD -N 32 --type $TYPE
R=$(python ./findseq.py ~/GG2_saves_backup/$SAVE --startsWith $OLD -N 32 --type $TYPE | head -1)
C=$(python ./findseq.py ~/GG2_saves_backup/$SAVE --startsWith $OLD -N 32 --type $TYPE | tail -1)
M=$(echo $C | grep '1 match')
if [[ "$C" != "1 match(es)" ]]; then
  echo "# of results: $C"
  echo "no match"
  exit
fi
#TYPE=$(echo $R | awk -F, '{print $1}' | awk '{print $1}' | sed 's/://')
OFFSET=$(echo $R | awk '{print $3}' | sed 's/://')
OLDC=$(echo $R | awk -F': ' '{print $2}')
echo "actual sequence: $OLDC"
OLD=$OLDC

did=$(idevice_id -l | head -n1)
WDIR="$HOME/iosbackup/$did/"
MANIFEST="$WDIR/Manifest.db"
id=$(sqlite3 $MANIFEST "SELECT fileID FROM Files WHERE domain='AppDomain-com.antonskv.GalaxyGenome' AND relativePath LIKE '%/$SAVE';")
echo "save game [$SAVE] manifest id: $id"
echo python ./patchseq.py "$WDIR/${id:0:2}/$id" --type $TYPE --offset $OFFSET --old $OLD --new $NEW
python ./patchseq.py "$WDIR/${id:0:2}/$id" --type $TYPE --offset $OFFSET --old $OLD --new $NEW
