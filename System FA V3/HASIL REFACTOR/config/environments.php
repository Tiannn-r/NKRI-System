<?php

return [
    'production_url' => rtrim((string) env('APP_PROD_URL', ''), '/'),
    'staging_url' => rtrim((string) env('APP_STAGING_URL', ''), '/'),
];
