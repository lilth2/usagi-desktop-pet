import unittest
from tools.recover_intel_build import retryable


class BuildRecoveryTests(unittest.TestCase):
    def test_retries_confirmed_provisioning_failure(self):
        self.assertTrue(retryable([{'runner_name': '', 'steps': []}],
                                 [{'message': 'The job was not acquired by Runner of type hosted even after multiple attempts'}]))

    def test_does_not_retry_cancel_without_infrastructure_evidence(self):
        self.assertFalse(retryable([{'runner_name': '', 'steps': []}], []))

    def test_retries_failed_network_and_upload_steps(self):
        for name in ('Verify build-machine network', 'Retry installer and report upload'):
            self.assertTrue(retryable([{'runner_name': 'mac', 'steps': [
                {'name': name, 'conclusion': 'failure'}]}], []))

    def test_application_failure_is_not_masked_by_upload_failure(self):
        self.assertFalse(retryable([{'runner_name': 'mac', 'steps': [
            {'name': 'Build and check Intel app and DMG', 'conclusion': 'failure'},
            {'name': 'Retry installer and report upload', 'conclusion': 'failure'}]}], []))


if __name__ == '__main__':
    unittest.main()
