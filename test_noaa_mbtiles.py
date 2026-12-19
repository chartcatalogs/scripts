#!/usr/bin/python
"""Tests for noaa_mbtiles.py, run on synthetic NOAA ArcGIS GeoJSON input
Part of the ChartCatalogs project
Licensed under GPLv2 or, at your will later version
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(REPO_DIR, 'noaa_mbtiles.py')
NO_BASELINE_KEY = object()


def feature(objectid, name, baseline, date_creat, size, **extra):
    properties = {'date_creat': date_creat, 'name': name, 'objectid': objectid, 'size': size}
    if baseline is not NO_BASELINE_KEY:
        properties['baseline'] = baseline
    return dict({'type': 'Feature', 'id': objectid, 'properties': properties}, **extra)


def expected_iso8601(date_creat):
    return datetime.strptime(date_creat, '%m %d %Y, %H:%M').strftime('%Y-%m-%dT%H:%M:%SZ')


class NoaaMbtilesTest(unittest.TestCase):
    def run_script(self, features):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'ncds.geojson')
            with open(path, 'w') as f:
                json.dump({'type': 'FeatureCollection', 'features': features}, f)
            return subprocess.run([sys.executable, SCRIPT, path], cwd=REPO_DIR,
                                  capture_output=True, text=True)

    def charts(self, result, count):
        self.assertEqual(result.returncode, 0, result.stderr)
        charts = ET.fromstring(result.stdout).findall('chart')
        self.assertEqual(len(charts), count)
        return charts

    def test_each_feature_becomes_a_chart(self):
        # Input order differs from both name and objectid order, so a sort would show.
        features = [
            feature(3, 'ncds_31b', 'https://example.test/ncds/mbtiles/ncds_31b.mbtiles',
                    '12 01 2023, 00:00', 604.68),
            feature(1, 'ncds_01a', 'https://example.test/ncds/mbtiles/ncds_01a.mbtiles',
                    '05 28 2024, 17:35', 595.78, geometry=None),
            feature(2, 'ncds_02b', 'https://example.test/ncds/mbtiles/ncds_02b.mbtiles',
                    '03 04 2024, 09:07', 12.5,
                    geometry={'type': 'Polygon', 'coordinates': [[[0, 0], [1, 0], [1, 1], [0, 0]]]}),
        ]
        titles = ['ncds_31b [604 MB]', 'ncds_01a [595 MB]', 'ncds_02b [12 MB]']
        charts = self.charts(self.run_script(features), 3)
        for chart, f, title in zip(charts, features, titles):
            properties = f['properties']
            self.assertEqual(chart.findtext('zipfile_location'), properties['baseline'])
            self.assertEqual(chart.findtext('number'), properties['name'])
            self.assertEqual(chart.findtext('title'), title)
            self.assertEqual(chart.findtext('format'), 'Sailing Chart, International Chart')
            self.assertEqual(chart.findtext('zipfile_datetime_iso8601'),
                             expected_iso8601(properties['date_creat']))

    def test_only_features_with_a_baseline_become_charts(self):
        features = [
            feature(1, 'ncds_01a', None, '05 28 2024, 17:35', 1.0),
            feature(6, 'ncds_03b', 'https://example.test/ncds_03b.mbtiles', '05 28 2024, 17:40', 6.0),
            feature(3, 'ncds_02a', NO_BASELINE_KEY, '05 28 2024, 17:37', 3.0),
            feature(2, 'ncds_01b', 'https://example.test/ncds_01b.mbtiles', '05 28 2024, 17:36', 2.0),
            feature(5, 'ncds_03a', None, '05 28 2024, 17:39', 5.0),
            feature(4, 'ncds_02b', 'https://example.test/ncds_02b.mbtiles', '05 28 2024, 17:38', 4.0),
        ]
        expected = [f['properties']['baseline'] for f in features if f['properties'].get('baseline')]
        charts = self.charts(self.run_script(features), len(expected))
        self.assertEqual([c.findtext('zipfile_location') for c in charts], expected)

    def test_empty_feature_list_gives_an_empty_catalog(self):
        result = self.run_script([])
        self.charts(result, 0)
        self.assertEqual(ET.fromstring(result.stdout).findtext('Header/title'), 'NOAA Raster Charts MBTiles')


if __name__ == '__main__':
    unittest.main()
