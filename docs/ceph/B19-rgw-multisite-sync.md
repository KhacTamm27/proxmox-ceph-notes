# B19 · RGW multisite (đồng bộ zone)

[← Mục lục](../../README.md) · Ceph · 18 lệnh · tên gốc: RGW multisite (sync)

Ký hiệu: `[chỉ đọc]` chỉ xem trạng thái, không thay đổi hệ thống; `⚠ NGUY HIỂM` phá hủy hoặc ảnh hưởng dịch vụ; không ghi chú gì là lệnh có thay đổi cấu hình hoặc trạng thái, đọc kỹ trước khi chạy.

[← B13 RGW và S3: user, bucket, quota](../ceph/B13-rgw-and-s3-radosgw-admin.md) · [B14 CephFS →](../ceph/B14-cephfs.md)

## Cấu trúc zone (Topology)

```bash
# [chỉ đọc] Liệt kê realm | Realms
# từ khóa: realm multisite
radosgw-admin realm list

# [chỉ đọc] Cấu hình zonegroup | Zonegroup config
# từ khóa: zonegroup multisite
radosgw-admin zonegroup get

# [chỉ đọc] Cấu hình zone | Zone config
# từ khóa: zone multisite
radosgw-admin zone get

# [chỉ đọc] Period hiện tại | Current period
# từ khóa: period multisite
radosgw-admin period get

# [chỉ đọc] Liệt kê zonegroup | List zonegroups
# từ khóa: zonegroup multisite
radosgw-admin zonegroup list
```

## Trạng thái đồng bộ (Sync status)

```bash
# [chỉ đọc] Trạng thái đồng bộ multisite | Multisite sync state
# từ khóa: sync multisite đồng bộ chậm
radosgw-admin sync status

# [chỉ đọc] Chi tiết một shard data sync bị tụt | One data-sync shard
# từ khóa: shard tụt data sync behind
radosgw-admin data sync status --source-zone=<zone> --shard-id=<n>

# [chỉ đọc] Trạng thái sync của một bucket | Sync state of a bucket
# từ khóa: bucket không sync
radosgw-admin bucket sync status --bucket=<bucket>

# [chỉ đọc] Danh sách lỗi sync gần đây | Sync errors
# từ khóa: lỗi sync multisite error
radosgw-admin sync error list

# [chỉ đọc] Bộ đếm sync (fetch bytes, lỗi, độ trễ) qua admin socket, chạy trên node RGW | RGW perf counters (data-sync-from-*)
# từ khóa: hiệu năng sync perf counter
ceph daemon client.rgw.<name> perf dump
```

## Thay đổi cấu hình (Config change)

```bash
# Áp thay đổi realm/zonegroup/zone (bắt buộc sau khi sửa) | Commit realm/zone changes
# từ khóa: commit period áp cấu hình multisite
radosgw-admin period update --commit

# Kéo realm về zone phụ (dùng key system user; không lưu vào history) | Pull realm on secondary
# từ khóa: realm pull zone phụ secondary
radosgw-admin realm pull --url=<primary-endpoint> --access-key=<key> --secret=<secret>

# Đổi endpoint của zone, sau đó period update --commit | Change zone endpoints
# từ khóa: đổi endpoint zone
radosgw-admin zone modify --rgw-zone=<zone> --endpoints=<url>
```

## Khôi phục đồng bộ (Sync repair)

```bash
# Chạy sync ngay cho một bucket | Force sync of a bucket
# từ khóa: ép sync bucket
radosgw-admin bucket sync run --bucket=<bucket> --source-zone=<zone>

# Dọn danh sách lỗi sync cũ sau khi đã xử lý | Clear old sync errors
# từ khóa: dọn lỗi sync
radosgw-admin sync error trim

# Tạm dừng hoặc bật lại sync một bucket | Pause/resume bucket sync
# từ khóa: tắt bật sync bucket
radosgw-admin bucket sync disable --bucket=<bucket> / radosgw-admin bucket sync enable --bucket=<bucket>

# ⚠ NGUY HIỂM: Ép full sync lại từ đầu rồi restart RGW; tốn băng thông, biện pháp cuối | Restart full data sync (last resort)
# từ khóa: full sync lại từ đầu init
radosgw-admin data sync init --source-zone=<zone>

# ⚠ NGUY HIỂM: Ép đồng bộ lại metadata (user, bucket) từ zone master | Restart metadata sync (last resort)
# từ khóa: metadata sync init
radosgw-admin metadata sync init
```

## Case và runbook dùng lệnh trong nhóm này

- [RGW multisite không đồng bộ: sync tụt shard, sync error, permission denied](../cases/ceph/rgw-multisite-sync-lag.md)
