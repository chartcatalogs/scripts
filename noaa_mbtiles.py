#!/usr/bin/python
"""Script to process the NOAA GeoJSON MBtiles list and convert it to the XML catalog format
Part of the ChartCatalogs project
Copyright (c) 2019 Pavel Kalian
Licensed under GPLv2 or, at yoir will later version
"""


import sys
from ChartCatalogs.RncChartCatalog import RncChartCatalog
from ChartCatalogs.Chart import Chart
from datetime import datetime
import json

catalog = RncChartCatalog()
catalog.title = 'NOAA Raster Charts MBTiles'

with open(sys.argv[1]) as f:
    data = json.load(f)
    for feature in data['features']:
        tileset = feature['properties']
        if not tileset.get('baseline'):
            continue
        chart = Chart()
        chart.chart_format = 'Sailing Chart, International Chart'
        chart.url = tileset['baseline']
        chart.number = tileset['name']
        chart.title = "%s [%i MB]" % (tileset['name'], tileset['size'])
        chart.zipfile_ts = datetime.strptime(tileset['date_creat'], '%m %d %Y, %H:%M')
        catalog.add_chart(chart)

catalog.print_xml()

