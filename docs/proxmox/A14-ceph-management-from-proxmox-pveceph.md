# A14 · Quản lý Ceph từ Proxmox (pveceph)

[← Mục lục](../../README.md) · Proxmox host · 16 lệnh · tên gốc: Ceph management from Proxmox (pveceph)

Ký hiệu: `[chỉ đọc]` chỉ xem trạng thái, không thay đổi hệ thống; `⚠ NGUY HIỂM` phá hủy hoặc ảnh hưởng dịch vụ; không ghi chú gì là lệnh có thay đổi cấu hình hoặc trạng thái, đọc kỹ trước khi chạy.

[← A13 Task, log và API](../proxmox/A13-tasks-logs-and-api.md)

## Cài đặt (Install)

```bash
# Cài gói Ceph | Install Ceph packages
# từ khóa: cài ceph
pveceph install

# Khởi tạo cấu hình Ceph | Initialize Ceph config
# từ khóa: khởi tạo ceph mạng public cluster
pveceph init --network <cidr> --cluster-network <cidr>
```

## MON

```bash
# Tạo MON trên node này | Create MON on this node
# từ khóa: tạo mon
pveceph mon create

# Xóa MON | Remove MON
# từ khóa: xóa mon
pveceph mon destroy <id>
```

## MGR

```bash
# Tạo MGR | Create MGR
# từ khóa: tạo mgr
pveceph mgr create

# Xóa MGR | Remove MGR
# từ khóa: xóa mgr
pveceph mgr destroy <id>
```

## OSD

```bash
# Tạo OSD từ đĩa | Create OSD
# từ khóa: tạo osd thêm đĩa thay đĩa
pveceph osd create /dev/<dev>

# ⚠ NGUY HIỂM: Xóa OSD (nguy hiểm) | Remove OSD (destructive)
# từ khóa: xóa osd thay đĩa destroy
pveceph osd destroy <osd-id> --cleanup
```

## Pool

```bash
# [chỉ đọc] Liệt kê pool | List pools
# từ khóa: pool danh sách
pveceph pool ls

# Tạo pool và storage | Create pool and storage
# từ khóa: tạo pool
pveceph pool create <pool> --size 3 --min_size 2 --crush_rule <rule> --add_storages 1

# Đổi tùy chọn pool | Change pool option
# từ khóa: pool target ratio
pveceph pool set <pool> --target_size_ratio 0.9

# ⚠ NGUY HIỂM: Xóa pool (nguy hiểm) | Delete pool (destructive)
# từ khóa: xóa pool
pveceph pool destroy <pool>
```

## CephFS

```bash
# Tạo MDS | Create MDS
# từ khóa: tạo mds cephfs
pveceph mds create

# Tạo CephFS | Create CephFS
# từ khóa: tạo cephfs
pveceph fs create --name <fs> --add-storage
```

## Dịch vụ (Services)

```bash
# Bật hoặc dừng dịch vụ Ceph trên node | Start or stop Ceph services on node
# từ khóa: start stop ceph service
pveceph start / pveceph stop
```

## Dọn dẹp (Cleanup)

```bash
# ⚠ NGUY HIỂM: Xóa cấu hình Ceph khỏi node (nguy hiểm) | Remove Ceph config from node (destructive)
# từ khóa: gỡ ceph purge
pveceph purge
```

## Case và runbook dùng lệnh trong nhóm này

- [Khôi phục quorum MON Ceph khi chỉ còn 1 MON sống (sửa monmap)](../runbooks/rb-ceph-mon-recovery-monmap.md)
- [Thay đĩa OSD hỏng](../cases/ceph/osd-replace-disk.md)
