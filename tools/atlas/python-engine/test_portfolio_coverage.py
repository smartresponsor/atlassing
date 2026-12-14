import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

import generate_quality_atlas_portfolio as portfolio


class PortfolioCoverage(unittest.TestCase):
    def test_enabled_missing_failed_last_known_and_empty_profile(self):
        with TemporaryDirectory() as raw:
            root = Path(raw)
            registry = root / 'registry.yaml'
            summary = root / 'summary.json'
            registry.write_text(yaml.safe_dump({'repositories': [
                {'component_id': key, 'component_title': key, 'enabled': key != 'disabled'}
                for key in ('scored', 'missing', 'disabled')
            ]}), encoding='utf-8')
            summary.write_text(json.dumps({'generated_at': '2026-10-08', 'failures': [
                {'component': 'scored'}, {'component': 'missing'}
            ]}), encoding='utf-8')
            snapshot = {
                'component': 'scored', 'title': 'Scored', 'snapshot': {'date': '2026-10-01', 'label': 'prior'},
                'profile_axes': {'test': {'one': 8}}, 'metrics': {'overall': {'score': 7}},
                'strengths': [], 'risks': [],
            }
            profiles = [
                {'id': 'test', 'title': 'Test', 'description': '', 'axes': [{'id': 'one', 'title': 'One'}]},
                {'id': 'empty', 'title': 'Empty', 'description': '', 'axes': [{'id': 'two', 'title': 'Two'}]},
            ]
            with patch.multiple(portfolio, REGISTRY_FILE=registry, LATEST_SUMMARY_FILE=summary, COMPONENTS_DIR=root):
                with patch.object(portfolio, 'load_components', return_value=[snapshot]), patch.object(portfolio, 'load_profiles', return_value=profiles):
                    data = portfolio.build_payload()
            coverage = data['coverage']
            self.assertEqual((coverage['enabled_count'], coverage['scored_count'], coverage['unassessed_count']), (2, 1, 1))
            self.assertEqual([(e['component'], e['score_status'], e['latest_run_status'], e['evidence_date'])
                              for e in coverage['components']], [
                ('missing', 'unassessed', 'failed', None), ('scored', 'last_known', 'failed', '2026-10-01')
            ])
            self.assertEqual(data['profiles'][0]['ecosystem_average'], 8)
            self.assertIsNone(data['profiles'][1]['ecosystem_average'])
            self.assertEqual(len(data['components']), 1)


if __name__ == '__main__':
    unittest.main()
