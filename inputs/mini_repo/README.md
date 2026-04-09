# Mini Repo with Intentional Bug

This mini repo is intentionally buggy for Assessment 2.

Bug: `is_refund_allowed` only parses `%Y-%m-%d`, but production payloads may contain ISO-8601 timestamps like `2026-04-01T00:00:00Z`.
