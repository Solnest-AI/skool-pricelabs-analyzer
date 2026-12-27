# Review one property

Run `python -B analyze.py example.json`. The first night is 40 above the recommendation, about 18.2%. A three-night minimum blocks the requested two-night stay. Review the restriction before considering a rate adjustment.

## File or connection

Copy example.json to private/review.json. Use your own listing ID as a string, the exact PMS identifier, three-letter currency, first and last nights inclusive, and requested stay length starting on the first night. Supply one row per night for up to 90 nights. Offered price in this report means the last PMS price reported by PriceLabs. It may lag the current quote.

- File mode uses `python -B analyze.py private/review.json`. Have Claude Code normalize your authorized export to the example fields. Use booking_status of Available, Booked or Blocked and retain unbookable when present. Set price to the recommendation, user_price to the last PMS price and min_stay to the effective arrival minimum. Use market only for a verified equivalent nightly comp. Never fill unknowns with made-up data.
- With the [STR Connections Kit](https://github.com/Solnest-AI/skool-str-connections), use pricelabs_list_listings to confirm the listing and PMS. Use pricelabs_get_listing_prices, pricelabs_list_overrides and optionally pricelabs_get_neighborhood_data. Bring verified values into file mode. Leave missing market figures blank. A market-wide average is not a same-date nightly quote.
- For direct API mode, store PRICELABS_API_KEY in your own environment via a secret manager. Never enter it in chat or the input file. Confirm API access and billing first. Remove sample rows, select current or future dates and run `python -B analyze.py private/review.json --live`. This requests a read-only price preview via POST /v1/listing_prices. It ignores local rows. A provider error or incomplete window stops the report. No other API routes are used.

Check arrival restrictions, override dates, price floors, weekend rules and actual bookability before drawing conclusions. Unknown values show as ?. No rates, restrictions, sync settings or schedules are changed.
