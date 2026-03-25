#!/bin/bash

# Script to download NOAA ENC charts list and convert it to the XML catalog format
#
# Part of the ChartCatalogs project
# Copyright (c) 2026 Dirk
# Licensed under GPLv2 or, at your will later version
#

if [ -z "${CHARTCATALOGS_TARGETDIR}" ]; then
  TARGETDIR='.'
else
  TARGETDIR="${CHARTCATALOGS_TARGETDIR}"
fi

CATALOGNAME='NOAA_ENC_Catalog.xml'

WORKDIR='/tmp'
rm -f ${WORKDIR}/noaa_enc.html
if wget -q -O ${WORKDIR}/noaa_enc.html https://charts.noaa.gov/ENCs/ENCs.shtml; then
  python3 ./noaa_enc.py ${WORKDIR}/noaa_enc.html > ${WORKDIR}/${CATALOGNAME}
  if xmllint --noout ${WORKDIR}/${CATALOGNAME} 2>&1 >/dev/null; then
    cat ${WORKDIR}/${CATALOGNAME} | xmllint --format - > ${TARGETDIR}/${CATALOGNAME}
    rm ${WORKDIR}/${CATALOGNAME}
  fi
  rm -f ${WORKDIR}/noaa_enc.html
fi
