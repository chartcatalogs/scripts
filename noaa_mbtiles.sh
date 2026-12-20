#!/bin/bash

# Script to download German IENC charts list and convert it to the XML catalog format 
#
# Part of the ChartCatalogs project
# Copyright (c) 2019 Pavel Kalian
# Licensed under GPLv2 or, at your will later version
#

if [ -z "${CHARTCATALOGS_TARGETDIR}" ]; then
  TARGETDIR='.'
else
  TARGETDIR="${CHARTCATALOGS_TARGETDIR}"
fi

CATALOGNAME='NOAA_MBTiles_Catalog.xml'

WORKDIR='/tmp'
rm -f ${WORKDIR}/ncds_mbtiles.geojson
if wget -q -O ${WORKDIR}/ncds_mbtiles.geojson 'https://gis.charttools.noaa.gov/arcgis/rest/services/MarineChart_Services/ncds_tilecache_metadata/MapServer/0/query?where=1%3D1&outFields=baseline%2Cdate_creat%2Cname%2Cobjectid%2Csize&orderByFields=objectid&returnGeometry=false&f=geojson'; then
  ./noaa_mbtiles.py ${WORKDIR}/ncds_mbtiles.geojson > ${WORKDIR}/${CATALOGNAME}
  if xmllint --noout ${WORKDIR}/${CATALOGNAME} 2>&1 >/dev/null; then
    cat ${WORKDIR}/${CATALOGNAME} | xmllint --format - >  ${TARGETDIR}/${CATALOGNAME}
    rm ${WORKDIR}/${CATALOGNAME}
  fi
fi

