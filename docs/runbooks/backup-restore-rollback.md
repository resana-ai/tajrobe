# Backup, restore and rollback

Tajrobe keeps its own data in one PostgreSQL database. Files, messages, payments and accounts are in Resana Core and are backed up with Core.

These steps were written from the code and the deployment files. They have not been rehearsed: do one restore on a copy before the first release.

## Backup

Before every update, and at least once a day:

```sh
pg_dump --format=custom --no-owner --file=tajrobe-$(date +%Y%m%d-%H%M).dump "$TAJROBE_BACKUP_URL"
pg_restore --list tajrobe-….dump | head   # the file can be read
```

`TAJROBE_BACKUP_URL` is a `postgresql://` address (without `+asyncpg`) of a role that can read every table. The dump holds personal data and bank account numbers: encrypt it, keep it away from the server and delete it after 30 days. With the Helm chart, CloudNativePG makes the backups instead; the bucket in `postgres.backups` must be set first.

## Update

1. Make a backup.
2. Build or pull the new images and note the tag or digest that is running now.
3. `docker compose -f compose.external.yaml up -d`. `tajrobe-migrate` runs once and everything else waits for it. If it fails, nothing new starts.
4. Check that `tajrobe-api` and `tajrobe-web` are healthy, sign in, and book one free session.

## Rollback

- **The migration did not run, or changed nothing:** start the old image tags again.
- **The migration ran:** restore the backup from step 1, then start the old image tags. Do not use `alembic downgrade` on real data: it drops the columns that the new version added.

Everything that was booked or paid after the backup is lost by a restore. Core still has the payments: compare them with the restored `ledger_entries` before you open the site again.

## Restore

```sh
docker compose -f compose.external.yaml stop tajrobe-web tajrobe-api tajrobe-relay tajrobe-consumer tajrobe-worker
createdb --owner=<migration role> tajrobe_restored
pg_restore --no-owner --exit-on-error --dbname=<address of tajrobe_restored> tajrobe-….dump
```

Point both database settings at `tajrobe_restored`, give the runtime role its table and sequence rights again, and start the services. Two things need a person afterwards:

- Events that Core sent after the backup are not sent again on their own. Core marks them as delivered; ask the Core operator to replay them, or move the offsets of the consumer group back to the time of the backup. An event that was already applied is skipped.
- People who deleted their data after the backup are in the restored copy again. Take the list of deletion requests from Core and delete them once more.
