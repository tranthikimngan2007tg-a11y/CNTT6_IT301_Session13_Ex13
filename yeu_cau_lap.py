"""Phát hiện yêu cầu đặt xe bị gửi lặp trên ứng dụng Xanh SM."""


def normalize(request):
    """Có sẵn. Yêu cầu chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return request.strip().upper()


def first_repeat_v1(requests):
    """So sánh từng yêu cầu với các yêu cầu trước; O(n^2) thời gian, O(1) bộ nhớ phụ."""
    for current_index in range(len(requests)):
        current_request = normalize(requests[current_index])
        for previous_index in range(current_index):
            if current_request == normalize(requests[previous_index]):
                return previous_index + 1, current_index + 1
    return None


def first_repeat_v2(requests):
    """Dùng dict lưu vị trí xuất hiện đầu tiên; O(n) thời gian trung bình, O(n) bộ nhớ phụ."""
    first_positions = {}
    for index, request in enumerate(requests):
        normalized_request = normalize(request)
        if normalized_request in first_positions:
            return first_positions[normalized_request], index + 1
        first_positions[normalized_request] = index + 1
    return None


def repeat_message(requests):
    """Dùng bảng băm để tạo thông báo; O(n) thời gian trung bình, O(n) bộ nhớ phụ."""
    repeat = first_repeat_v2(requests)
    if repeat is None:
        return "Không có yêu cầu lặp trong %d yêu cầu." % len(requests)

    first_position, repeat_position = repeat
    normalized_request = normalize(requests[repeat_position - 1])
    return "Yêu cầu thứ %d (%s) lặp lại yêu cầu thứ %d." % (
        repeat_position,
        normalized_request,
        first_position,
    )


if __name__ == "__main__":
    requests = ["KH001>NOIBAI", "KH002>HOANKIEM", "KH003>MYDINH", "kh002>hoankiem ", "KH001>NOIBAI"]
    print(first_repeat_v1(requests), first_repeat_v2(requests))
    print(repeat_message(requests))
    print(repeat_message(["KH001>NOIBAI", "KH001>MYDINH", "KH002>NOIBAI"]))
    print(repeat_message([]))
    big = ["KH%06d>Q1" % i for i in range(200000)] + ["kh000123>q1"]
    print(repeat_message(big))
