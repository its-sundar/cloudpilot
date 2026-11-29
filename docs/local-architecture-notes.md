# Local architecture notes

These short notes support CloudPilot's offline learning demo. They are project notes, not AWS
service documentation or a production architecture review.

## Start with a simple application

For a small first version, keep the application in one API and use one relational database for
related records such as books, customers, and orders. A simple structure is easier to build and
operate while requirements are still changing. Split components into separate services only when
independent scaling, ownership, or reliability needs justify the added operational work.

## Preserve order details

An order can contain several order items. Store each item separately with its quantity and the
price at the time of purchase. Keeping the purchase-time price preserves the order total if the
catalog price changes later.

## Protect customer and order data

Require staff sign-in for administrative actions and grant each role only the access it needs.
Keep credentials out of source code. Before production, define database backup and restore
procedures and verify that they work.

## Keep book images separate from order records

Store file content such as book cover images and reference documents in object storage. Store structured data—books, orders, budgets, and application briefs—in PostgreSQL. When a file belongs to a record, save its object key and description in PostgreSQL. Restrict file access to the application role that needs it.
