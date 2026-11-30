# A7 · HA và replication

[← Mục lục](../../README.md) · Proxmox host · 19 lệnh · tên gốc: High availability and replication

Ký hiệu: `[chỉ đọc]` chỉ xem trạng thái, không thay đổi hệ thống; `⚠ NGUY HIỂM` phá hủy hoặc ảnh hưởng dịch vụ; không ghi chú gì là lệnh có thay đổi cấu hình hoặc trạng thái, đọc kỹ trước khi chạy.

[← A6 Backup và khôi phục](../proxmox/A06-backup-and-restore.md) · [A8 Mạng →](../proxmox/A08-network.md)

## Trạng thái (Status)

```bash
# [chỉ đọc] Trạng thái CRM, LRM và từng tài nguyên HA | CRM, LRM and resource states
# từ khóa: ha trạng thái fence error freeze
ha-manager status

# [chỉ đọc] Xem các tài nguyên HA đã cấu hình | Configured HA resources
# từ khóa: ha cấu hình
ha-manager config
```

## Tài nguyên HA (Resources)

```bash
# Đưa VM vào HA | Add VM to HA
# từ khóa: thêm ha vm
ha-manager add vm:<vmid> --state started

# Đổi trạng thái HA của VM | Change HA state
# từ khóa: ha disabled started error reset
ha-manager set vm:<vmid> --state disabled

# Gỡ VM khỏi HA | Remove from HA
# từ khóa: gỡ ha remove
ha-manager remove vm:<vmid>
```

## Nhóm (Groups)

```bash
# Tạo nhóm HA (chỉ PVE 8; PVE 9 đã thay bằng HA rules) | Create HA group (PVE 8 only; PVE 9 uses rules)
# từ khóa: ha group nhóm ưu tiên node
ha-manager groupadd <group> --nodes node1:2,node2:1

# Rule ưu tiên/giới hạn VM chạy trên các node (PVE 9, thay HA group) | Node affinity rule (PVE 9)
# từ khóa: ha rule affinity node group pve9 ưu tiên node
ha-manager rules add node-affinity <rule> --resources vm:<vmid> --nodes <node1>,<node2>

# Rule tách hai VM ra hai node khác nhau (PVE 9), ví dụ hai web/DC dự phòng | Keep VMs apart (PVE 9)
# từ khóa: ha anti affinity tách vm keep separate pve9
ha-manager rules add resource-affinity <rule> --affinity negative --resources vm:<vmid1>,vm:<vmid2>

# [chỉ đọc] Xem các HA rule đã khai báo (PVE 9) | List HA rules (PVE 9)
# từ khóa: ha rule affinity xem
ha-manager rules config
```

## Di chuyển (Move)

```bash
# Live migrate VM đang trong HA | Live migrate an HA VM
# từ khóa: ha migrate
ha-manager migrate vm:<vmid> <node>

# Dừng, chuyển rồi bật lại VM HA | Stop, move, start
# từ khóa: ha relocate
ha-manager relocate vm:<vmid> <node>
```

## Bảo trì (Maintenance)

```bash
# Bật chế độ bảo trì node, HA tự dời VM đi (PVE 7.3 trở lên) | Maintenance mode (PVE 7.3+)
# từ khóa: bảo trì maintenance node ha
ha-manager crm-command node-maintenance enable <node>

# Tắt chế độ bảo trì node | Leave maintenance mode
# từ khóa: kết thúc bảo trì maintenance
ha-manager crm-command node-maintenance disable <node>

# Tạm vô hiệu HA toàn cluster, giữ nguyên trạng thái dịch vụ (PVE 9), dùng khi bảo trì switch/mạng | Disarm HA cluster-wide (PVE 9)
# từ khóa: ha disarm freeze bảo trì toàn cluster fencing
ha-manager crm-command disarm-ha freeze

# Bật lại HA sau khi disarm (PVE 9) | Re-arm HA (PVE 9)
# từ khóa: ha arm bật lại sau bảo trì
ha-manager crm-command arm-ha
```

## Dịch vụ (Services)

```bash
# [chỉ đọc] Trạng thái các daemon HA | HA daemons
# từ khóa: ha crm lrm service
systemctl status pve-ha-crm pve-ha-lrm
```

## Replication

```bash
# [chỉ đọc] Liệt kê job replication | Replication jobs
# từ khóa: replication sao chép zfs job
pvesr list

# [chỉ đọc] Trạng thái replication | Replication state
# từ khóa: replication lỗi trạng thái
pvesr status

# Tạo job replication ZFS | Create ZFS replication job
# từ khóa: tạo replication zfs lịch
pvesr create-local-job <vmid>-<n> <target-node> --schedule "*/15"
```

## Case và runbook dùng lệnh trong nhóm này

- [HA: VM không tự chạy lại trên node khác, trạng thái error hoặc fence](../cases/pve/ha-no-restart.md)
- [Một node chết hẳn (hỏng phần cứng): khôi phục dịch vụ](../cases/pve/node-dead-recovery.md)
- [Node dừng: HA khởi động lại đồng loạt VM làm tràn RAM (domino)](../cases/pve/ha-domino.md)
- [Bảo trì production: tắt HA và đặt cờ bảo trì Ceph trước khi tắt node](../runbooks/rb-prod-maintenance.md)
- [PVE host hỏng đĩa boot, không có backup cấu hình: kiểm kê và dựng lại node](../cases/pve/pve-host-rebuild-no-config-backup.md)
- [Di chuyển VM giữa hai cluster Proxmox bằng remote migration](../runbooks/rb-pve-cross-cluster-migrate.md)
- [Xóa node Proxmox khỏi cluster an toàn (VM, HA và Ceph)](../runbooks/rb-pve-remove-node.md)
- [Proxmox ZFS replication: cấu hình và kiểm thử khôi phục VM](../runbooks/rb-pve-zfs-replication.md)
