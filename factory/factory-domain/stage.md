# Stage

Stage là quá trình làm một Task từ mở phiên đến đóng Task.

Stage gồm Task đó, các phiên, các lần duyệt và `output`.

Stage không phải đơn vị công việc. Task là đơn vị công việc.

Ba stage: giao diện, kịch bản, triển khai. Mỗi stage ứng với một Task con của Task tổng. Stage kết thúc khi Task của nó đóng.

Đổi phiên không phải mở stage mới.

Stage triển khai diễn ra theo thứ tự: assignee đọc handover của stage trước và `output` liên quan trước khi làm mã; làm mã xong thì gửi mã lên rồi mới ghi handover.
