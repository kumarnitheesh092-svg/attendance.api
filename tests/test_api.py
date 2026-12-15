def add_student(client, roll_no='101', name='Asha'):
    response = client.post(
        '/api/v1/students', json={'roll_no': roll_no, 'name': name, 'class_name': '10-A'}
    )
    assert response.status_code == 201
    return response.json()


def mark(client, student_id, day, status):
    return client.post(
        '/api/v1/attendance',
        json={'student_id': student_id, 'attendance_date': day, 'status': status},
    )


def test_health(client):
    assert client.get('/health').json() == {'status': 'ok'}


def test_add_and_list_students(client):
    add_student(client, '102', 'Bala')
    add_student(client, '101', 'Asha')
    names = [s['name'] for s in client.get('/api/v1/students').json()]
    assert names == ['Asha', 'Bala']


def test_duplicate_roll_number(client):
    add_student(client)
    response = client.post(
        '/api/v1/students', json={'roll_no': '101', 'name': 'Other', 'class_name': '10-A'}
    )
    assert response.status_code == 409


def test_mark_then_change_attendance(client):
    student = add_student(client)
    first = mark(client, student['id'], '2026-12-15', 'present')
    assert first.status_code == 201
    second = mark(client, student['id'], '2026-12-15', 'absent')
    assert second.status_code == 200
    assert second.json()['status'] == 'absent'
    assert first.json()['id'] == second.json()['id']


def test_unknown_student_and_bad_status(client):
    assert mark(client, 999, '2026-12-15', 'present').status_code == 404
    student = add_student(client)
    assert mark(client, student['id'], '2026-12-15', 'late').status_code == 422


def test_attendance_on_a_day(client):
    asha = add_student(client, '101', 'Asha')
    bala = add_student(client, '102', 'Bala')
    mark(client, asha['id'], '2026-12-15', 'present')
    mark(client, bala['id'], '2026-12-15', 'absent')
    mark(client, asha['id'], '2026-12-16', 'present')
    records = client.get('/api/v1/attendance', params={'day': '2026-12-15'}).json()
    assert len(records) == 2


def test_student_wise_records_and_summary(client):
    student = add_student(client)
    mark(client, student['id'], '2026-12-14', 'present')
    mark(client, student['id'], '2026-12-15', 'present')
    mark(client, student['id'], '2026-12-16', 'absent')
    records = client.get(f"/api/v1/students/{student['id']}/attendance").json()
    assert [r['attendance_date'] for r in records] == ['2026-12-14', '2026-12-15', '2026-12-16']
    summary = client.get(f"/api/v1/students/{student['id']}/summary").json()
    assert summary['total_days'] == 3
    assert summary['present'] == 2
    assert summary['absent'] == 1
    assert summary['percentage'] == 66.67


def test_summary_with_no_records(client):
    student = add_student(client)
    summary = client.get(f"/api/v1/students/{student['id']}/summary").json()
    assert summary['total_days'] == 0
    assert summary['percentage'] == 0.0


def test_delete_student_removes_records(client):
    student = add_student(client)
    mark(client, student['id'], '2026-12-15', 'present')
    assert client.delete(f"/api/v1/students/{student['id']}").status_code == 204
    assert client.get(f"/api/v1/students/{student['id']}").status_code == 404
    assert client.get('/api/v1/attendance', params={'day': '2026-12-15'}).json() == []
