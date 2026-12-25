#!/bin/sh

BACKUPDIR=$HOME/iosbackup

#  100gb of 1tb used and the last backup was 17gb
#
idevicepair pair
mkdir -p $BACKUPDIR
#idevicebackup2 backup --full $BACKUPDIR
idevicebackup2 backup $BACKUPDIR
cd $BACKUPDIR/$(idevice_id -l | head -n1)

#
#  get game's package namespace
#
SEARCH_NGRAM=$1
ideviceinstaller list | grep -i $SEARCH_NGRAM
