# Changes from v1 to v2

Date: 2026-03-03 15:04:44.839520

- business_hours changed from {} to {'days': [], 'start': '8am', 'end': '6pm', 'timezone': ''}
- integration_constraints changed from [] to ['Never create sprinkler jobs in ServiceTrade']
- call_transfer_rules changed from {'timeout_seconds': '', 'retry_count': '', 'failure_message': ''} to {'timeout_seconds': '60', 'retry_count': '', 'failure_message': ''}
- services_supported changed from [] to ['Sprinkler Systems']
- emergency_routing_rules changed from [] to ['Emergency calls must be routed immediately to designated contact']
