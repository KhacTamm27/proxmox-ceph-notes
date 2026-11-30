# B13 · RGW và S3: user, bucket, quota

[← Mục lục](../../README.md) · Ceph · 79 lệnh · tên gốc: RGW and S3 (radosgw-admin)

Ký hiệu: `[chỉ đọc]` chỉ xem trạng thái, không thay đổi hệ thống; `⚠ NGUY HIỂM` phá hủy hoặc ảnh hưởng dịch vụ; không ghi chú gì là lệnh có thay đổi cấu hình hoặc trạng thái, đọc kỹ trước khi chạy.

[← B12 RBD (đĩa VM)](../ceph/B12-rbd-vm-disks.md) · [B19 RGW multisite (đồng bộ zone) →](../ceph/B19-rgw-multisite-sync.md)

## Dịch vụ & cấu hình (Service & config)

```bash
# [chỉ đọc] Trạng thái daemon RGW | RGW daemon state
# từ khóa: rgw service s3 503 treo
systemctl status ceph-radosgw@rgw.<name>

# Khởi động lại một RGW (nhiều RGW sau load balancer thì làm lần lượt) | Restart one RGW daemon
# từ khóa: restart rgw khởi động lại s3 gateway
systemctl restart ceph-radosgw@rgw.<name>

# [chỉ đọc] Log RGW 30 phút gần nhất | RGW log, last 30 min
# từ khóa: log rgw lỗi s3 gateway journal
journalctl -u ceph-radosgw@rgw.<name> --since "30 min ago"

# [chỉ đọc] Các tùy chọn RGW đang đặt tập trung | RGW options set centrally
# từ khóa: cấu hình rgw config option
ceph config dump | grep rgw

# [chỉ đọc] Dynamic resharding có đang bật không | Is dynamic resharding on
# từ khóa: dynamic reshard tự động chia shard
ceph config get client.rgw rgw_dynamic_resharding

# [chỉ đọc] Ngưỡng object mỗi shard index (mặc định 100000) | Objects per index shard threshold
# từ khóa: số object mỗi shard large omap
ceph config get client.rgw rgw_max_objs_per_shard

# Đổi tùy chọn RGW (cần restart RGW với nhiều tùy chọn) | Change an RGW option
# từ khóa: đổi cấu hình rgw
ceph config set client.rgw <option> <value>

# [chỉ đọc] Kiểm tra lệnh/tùy chọn có trên bản Ceph đang chạy không (vd ratelimit, stale) | Check a subcommand exists on this version
# từ khóa: help kiểm tra lệnh phiên bản có hỗ trợ không
radosgw-admin --help | grep -i <keyword>

# [chỉ đọc] Phiên bản các daemon Ceph đang chạy (kể cả RGW) | Running Ceph versions
# từ khóa: phiên bản ceph version rgw
ceph versions
```

## User (Users)

```bash
# [chỉ đọc] Liệt kê user S3 | List users
# từ khóa: user s3 danh sách
radosgw-admin user list

# [chỉ đọc] Chi tiết user và key | User detail and keys
# từ khóa: user key suspended quota 403
radosgw-admin user info --uid=<uid>

# Tạo user S3 | Create user
# từ khóa: tạo user s3
radosgw-admin user create --uid=<uid> --display-name=<name>

# Sửa thông số user | Change user
# từ khóa: sửa user max bucket
radosgw-admin user modify --uid=<uid> --max-buckets=<n>

# Khóa hoặc mở lại user | Suspend or enable
# từ khóa: suspend khóa user 403
radosgw-admin user suspend --uid=<uid> / radosgw-admin user enable --uid=<uid>

# Đổi UID của user (bucket đi theo) | Rename a user
# từ khóa: đổi tên user s3 rename uid
radosgw-admin user rename --uid=<uid> --new-uid=<new-uid>

# Tính lại dung lượng và số object của user (số liệu quota dùng) | Recalculate user usage
# từ khóa: dung lượng user thống kê quota stats
radosgw-admin user stats --uid=<uid> --sync-stats

# [chỉ đọc] Kiểm tra tính nhất quán thông tin user | Check user consistency
# từ khóa: kiểm tra user lỗi
radosgw-admin user check --uid=<uid>

# ⚠ NGUY HIỂM: Xóa user và dữ liệu (nguy hiểm) | Delete user and data (destructive)
# từ khóa: xóa user purge
radosgw-admin user rm --uid=<uid> --purge-data

# [chỉ đọc] Liệt kê UID dạng JSON gọn, dùng trong script | List user ids (fast)
# từ khóa: liệt kê user json script
radosgw-admin metadata list user
```

## Khóa & quyền admin (Keys & caps)

```bash
# Tạo key S3 mới | New S3 key
# từ khóa: key access secret tạo key
radosgw-admin key create --uid=<uid> --key-type=s3 --gen-access-key --gen-secret

# Xóa key | Remove key
# từ khóa: xóa key
radosgw-admin key rm --uid=<uid> --access-key=<key>

# Tạo subuser | Create subuser
# từ khóa: subuser
radosgw-admin subuser create --uid=<uid> --subuser=<uid>:<sub> --access=full

# Cấp quyền Admin Ops API cho user (exporter, dashboard); chỉ cấp read nếu chỉ giám sát | Grant Admin Ops API caps
# từ khóa: caps admin api exporter dashboard quyền
radosgw-admin caps add --uid=<uid> --caps="users=read;buckets=read;usage=read"

# Thu hồi quyền Admin Ops API | Remove Admin Ops API caps
# từ khóa: thu hồi caps quyền admin
radosgw-admin caps rm --uid=<uid> --caps="users=*;buckets=*"

# Đặt user hệ thống, dùng cho đồng bộ multisite; không cấp cho user thường | Mark as system user (multisite)
# từ khóa: system user multisite sync
radosgw-admin user modify --uid=<uid> --system
```

## Bucket & object (Buckets & objects)

```bash
# [chỉ đọc] Liệt kê bucket | List buckets
# từ khóa: bucket danh sách
radosgw-admin bucket list

# [chỉ đọc] Bucket của một user | Buckets of a user
# từ khóa: bucket user
radosgw-admin bucket list --uid=<uid>

# [chỉ đọc] Dung lượng, số object, số shard của bucket | Bucket size, objects, shards
# từ khóa: bucket dung lượng quota shard
radosgw-admin bucket stats --bucket=<bucket>

# [chỉ đọc] Liệt kê object trong bucket (giới hạn số dòng) | List objects in a bucket
# từ khóa: liệt kê object trong bucket list object
radosgw-admin bucket list --bucket=<bucket> --max-entries=<n>

# [chỉ đọc] Metadata của một object (kích thước, manifest, etag) | Object metadata
# từ khóa: thông tin object metadata
radosgw-admin object stat --bucket=<bucket> --object=<object>

# [chỉ đọc] Bucket id, owner, thời điểm tạo | Bucket id and owner
# từ khóa: bucket id owner metadata
radosgw-admin metadata get bucket:<bucket>

# Gắn bucket sang user khác (bước 1 chuyển chủ) | Link bucket to a user
# từ khóa: chuyển bucket sang user link
radosgw-admin bucket link --bucket=<bucket> --uid=<uid>

# Đổi owner của object/ACL sau khi link (bước 2) | Change owner of objects
# từ khóa: đổi chủ bucket chown owner
radosgw-admin bucket chown --bucket=<bucket> --uid=<uid>

# Gỡ bucket khỏi user (bucket vẫn còn) | Unlink bucket from user
# từ khóa: gỡ bucket khỏi user unlink
radosgw-admin bucket unlink --bucket=<bucket> --uid=<uid>

# ⚠ NGUY HIỂM: Xóa bucket (nguy hiểm) | Delete bucket (destructive)
# từ khóa: xóa bucket
radosgw-admin bucket rm --bucket=<bucket> --purge-objects
```

## Index & chia shard (Index & reshard)

```bash
# [chỉ đọc] Bucket vượt giới hạn shard (nguyên nhân large omap) | Objects per shard and fill status
# từ khóa: large omap shard bucket index rgw
radosgw-admin bucket limit check

# Kiểm tra index của bucket | Index check
# từ khóa: bucket index kiểm tra
radosgw-admin bucket check --bucket=<bucket>

# ⚠ NGUY HIỂM: Sửa index bucket; chạy không --fix trước để xem (có từ lâu; Reef thêm bucket check olh/unlinked) | Repair bucket index
# từ khóa: sửa index bucket fix
radosgw-admin bucket check --bucket=<bucket> --check-objects --fix

# [chỉ đọc] Xem entry index thô khi index lệch | Raw bucket index entries
# từ khóa: index thô bi list debug
radosgw-admin bi list --bucket=<bucket> --max-entries=<n>

# [chỉ đọc] Các reshard đang chờ | Queued reshards
# từ khóa: reshard hàng đợi
radosgw-admin reshard list

# [chỉ đọc] Trạng thái reshard của bucket | Reshard state
# từ khóa: reshard trạng thái
radosgw-admin reshard status --bucket=<bucket>

# Xếp lịch reshard bucket | Queue a reshard
# từ khóa: lên lịch reshard
radosgw-admin reshard add --bucket=<bucket> --num-shards=<n>

# Chạy hàng đợi reshard ngay | Process reshard queue
# từ khóa: chạy reshard
radosgw-admin reshard process

# Hủy reshard đang chờ | Cancel a queued reshard
# từ khóa: hủy reshard
radosgw-admin reshard cancel --bucket=<bucket>

# Reshard index của bucket | Reshard bucket index
# từ khóa: reshard large omap shard
radosgw-admin bucket reshard --bucket=<bucket> --num-shards=<n>

# [chỉ đọc] Instance index cũ còn sót sau reshard (nguồn large omap) (có từ Luminous 12.2.11/Mimic) | Old index instances left by reshard
# từ khóa: stale instances large omap sau reshard
radosgw-admin reshard stale-instances list

# ⚠ NGUY HIỂM: Xóa instance index cũ; KHÔNG dùng trên cụm multisite | Remove stale index instances
# từ khóa: xóa stale instances
radosgw-admin reshard stale-instances rm

# [chỉ đọc] Các key trong object index (kiểm tra large omap) | Keys in an index object (large omap check)
# từ khóa: large omap index bucket
rados -p <index-pool> listomapkeys <object>
```

## Hạn mức & giới hạn tốc độ (Quota & rate limit)

```bash
# Đặt quota cho user | Set user quota
# từ khóa: quota user vượt quota 403
radosgw-admin quota set --quota-scope=user --uid=<uid> --max-size=<bytes> --max-objects=<n>

# Đặt quota cho bucket | Set bucket quota
# từ khóa: quota bucket
radosgw-admin quota set --quota-scope=bucket --uid=<uid> --max-size=<bytes>

# Quota riêng cho một bucket (khác với mặc định theo user) | Quota for one bucket
# từ khóa: quota một bucket
radosgw-admin quota set --quota-scope=bucket --bucket=<bucket> --max-size=<bytes>

# Bật quota | Enable quota
# từ khóa: bật quota
radosgw-admin quota enable --quota-scope=user --uid=<uid>

# Tắt quota của user | Disable user quota
# từ khóa: tắt quota
radosgw-admin quota disable --quota-scope=user --uid=<uid>

# [chỉ đọc] Xem quota toàn cục | Global quota
# từ khóa: quota toàn cục global
radosgw-admin global quota get

# Giới hạn số thao tác đọc/ghi mỗi phút của user (Quincy+), sau đó ratelimit enable | Per-user rate limit (Quincy+)
# từ khóa: giới hạn tốc độ rate limit chặn user spam
radosgw-admin ratelimit set --ratelimit-scope=user --uid=<uid> --max-read-ops=<n> --max-write-ops=<n>

# Bật giới hạn tốc độ cho user (Quincy+) | Enable user rate limit
# từ khóa: bật rate limit
radosgw-admin ratelimit enable --ratelimit-scope=user --uid=<uid>

# [chỉ đọc] Xem giới hạn tốc độ đang đặt cho user (Quincy+) | Show user rate limit (Quincy+)
# từ khóa: xem rate limit user giới hạn tốc độ
radosgw-admin ratelimit get --ratelimit-scope=user --uid=<uid>

# Gỡ (tắt) giới hạn tốc độ của user | Disable user rate limit
# từ khóa: tắt rate limit gỡ giới hạn
radosgw-admin ratelimit disable --ratelimit-scope=user --uid=<uid>

# Giới hạn số thao tác đọc/ghi mỗi phút của một bucket (Quincy+) | Per-bucket rate limit (Quincy+)
# từ khóa: rate limit bucket giới hạn tốc độ bucket
radosgw-admin ratelimit set --ratelimit-scope=bucket --bucket=<bucket> --max-read-ops=<n> --max-write-ops=<n>

# Bật giới hạn tốc độ cho bucket | Enable bucket rate limit
# từ khóa: bật rate limit bucket
radosgw-admin ratelimit enable --ratelimit-scope=bucket --bucket=<bucket>

# [chỉ đọc] Xem giới hạn tốc độ của bucket | Show bucket rate limit
# từ khóa: xem rate limit bucket
radosgw-admin ratelimit get --ratelimit-scope=bucket --bucket=<bucket>

# [chỉ đọc] Xem giới hạn tốc độ toàn cục (user, bucket, ẩn danh) | Global rate limits
# từ khóa: rate limit toàn cục global
radosgw-admin global ratelimit get

# Giới hạn truy cập ẩn danh (bucket public); áp dụng sau khi restart RGW | Limit anonymous access
# từ khóa: giới hạn truy cập ẩn danh anonymous public
radosgw-admin global ratelimit set --ratelimit-scope=anonymous --max-read-ops=<n>

# Bật giới hạn toàn cục cho truy cập ẩn danh | Enable global anonymous limit
# từ khóa: bật rate limit toàn cục
radosgw-admin global ratelimit enable --ratelimit-scope=anonymous
```

## Mức sử dụng (Usage)

```bash
# [chỉ đọc] Xem log sử dụng | Usage log
# từ khóa: usage băng thông thống kê
radosgw-admin usage show --uid=<uid>

# [chỉ đọc] Usage theo khoảng ngày (cần rgw_enable_usage_log) | Usage in a date range
# từ khóa: usage theo ngày băng thông
radosgw-admin usage show --uid=<uid> --start-date=<YYYY-MM-DD> --end-date=<YYYY-MM-DD>

# ⚠ NGUY HIỂM: Xóa usage log cũ của user; không kèm --uid là xóa của mọi user | Trim usage log
# từ khóa: dọn usage log exporter chậm
radosgw-admin usage trim --uid=<uid> --end-date=<YYYY-MM-DD>
```

## Dọn rác & vòng đời (GC & lifecycle)

```bash
# [chỉ đọc] Rác đang chờ dọn | Pending garbage
# từ khóa: gc rác dung lượng không giảm
radosgw-admin gc list --include-all

# Chạy dọn rác ngay | Run GC now
# từ khóa: gc dọn rác giải phóng dung lượng
radosgw-admin gc process

# Dọn rác cả mục chưa tới hạn (giải phóng chỗ gấp) | Run GC including unexpired
# từ khóa: dọn rác gc ngay giải phóng dung lượng
radosgw-admin gc process --include-all

# [chỉ đọc] Trạng thái lifecycle | Lifecycle status
# từ khóa: lifecycle vòng đời xóa tự động
radosgw-admin lc list

# [chỉ đọc] Xem rule lifecycle của bucket | Lifecycle config of a bucket
# từ khóa: lifecycle rule bucket
radosgw-admin lc get --bucket=<bucket>

# Chạy lifecycle ngay | Run lifecycle now
# từ khóa: lifecycle chạy ngay
radosgw-admin lc process

# Chạy lifecycle ngay cho một bucket | Run lifecycle for one bucket
# từ khóa: chạy lifecycle một bucket
radosgw-admin lc process --bucket=<bucket>
```

## Placement & dữ liệu dư (Placement & orphans)

```bash
# [chỉ đọc] Các placement target/storage class | Placement targets
# từ khóa: placement storage class
radosgw-admin zonegroup placement list

# [chỉ đọc] Pool data/index/extra của từng placement | Zone placement pools
# từ khóa: pool của placement
radosgw-admin zone placement list

# [chỉ đọc] Danh sách object RADOS của bucket (nền cho tìm orphan) | RADOS objects of a bucket
# từ khóa: radoslist orphan
radosgw-admin bucket radoslist --bucket=<bucket>

# [chỉ đọc] Liệt kê object RADOS mồ côi (rất chậm, không tự xóa) (Octopus trở lên) | Find orphan RADOS objects
# từ khóa: orphan object mồ côi dư dung lượng
rgw-orphan-list <data-pool>

# Ghi lại toàn bộ object (đổi placement/nén); tốn IO | Rewrite all objects
# từ khóa: rewrite object đổi nén placement
radosgw-admin bucket rewrite --bucket=<bucket>
```

## Case và runbook dùng lệnh trong nhóm này

- [RGW/S3 trả 503 hoặc timeout, upload lỗi](../cases/ceph/rgw-503.md)
- [RGW/S3 thao tác thường ngày: liệt kê user, bucket, tạo user, key, quota (có ví dụ)](../runbooks/rb-rgw-daily-ops.md)
- [RGW multisite không đồng bộ: sync tụt shard, sync error, permission denied](../cases/ceph/rgw-multisite-sync-lag.md)
- [RGW/S3: giới hạn tốc độ (rate limit) cho user, bucket và truy cập ẩn danh](../runbooks/rb-rgw-ratelimit.md)
- [Bảng mã lỗi S3 thường gặp từ RGW và cách xử lý](../cases/ceph/rgw-s3-error-codes.md)
- [Xem lại Access Key và Secret Key của user S3](../cases/ceph/rgw-view-s3-keys.md)
- [RGW/S3 trả 403 (AccessDenied, SignatureDoesNotMatch, QuotaExceeded)](../cases/ceph/rgw-403.md)
- [Pool RGW chiếm nhiều dung lượng hơn tổng các bucket (GC, multipart dở, orphan)](../cases/ceph/rgw-pool-space-gap.md)
- [Large omap objects (thường do bucket index RGW)](../cases/ceph/large-omap.md)
- [Cluster đầy khẩn cấp: ghi bị chặn (OSD_FULL), backfill_toofull](../cases/ceph/cluster-full-emergency.md)
