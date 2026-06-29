# API Authentication Troubleshooting 

## Common Issues 
- 401 Unauthorized: Check your API key and headers.
- 403 Forbidden: The API key lacks permissions for the requested resource.
- 429 Too Many Requests: You have exceeded rate limits.

## steps 
1. Verify your API key is active in the dashboard.
2. Ensure you are sending the `Authorization: Bearer <token>` header.
3. For rate limits, implement exponential backoff or contact support to increase your quota.

