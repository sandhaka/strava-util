# Garmin to Strava FIT Uploader

## Problem
Garmin devices allow exporting activities as `.fit` files, but Strava requires uploads through its API with authentication. Uploading many files manually is slow and inconvenient.

## Approach
This script automates bulk uploads of `.fit` files to Strava using the official web API.

- **OAuth2 Authentication**: Guides the user through authorization to obtain access and refresh tokens.
- **Token Refresh**: Automatically refreshes tokens during long uploads.
- **Batch Upload**: Iterates over all `.fit` files in a given directory, sorted by size.
- **Interactive Control**: Pauses after a configurable number of uploads to let the user decide how to continue.
- **Error Handling**: Reports failed uploads with status codes and messages.

## Setup
1. Clone this repository.
2. Edit the script to set your own Strava app credentials:
   ```python
   CLIENT_ID = "your_client_id"
   CLIENT_SECRET = "your_client_secret"