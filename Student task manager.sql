create database student_task_manager;

use student_task_manager;
create table students
(
student_id int primary key auto_increment,
first_name varchar(100),
last_name varchar(100),
gender varchar(20),
mobile_no varchar(20),
email varchar(100),
course_name varchar(100),
admission_date date
);

insert into students
(
first_name,
last_name,
gender,
mobile_no,
email,
course_name,
admission_date
)
values
('Rahul', 'Patil', 'Male', '9284348776', 'rahul@test.com', 'Python', curdate());

use student_task_manager
select * from students;

create table attendance
(
attendance_id int PRIMARY KEY auto_increment,
student_id int,
attendance_date date,
attendance_status varchar(20),
FOREIGN KEY (student_id)
references students(student_id)
);

show databases;

show tables;

describe attendance;

alter table attendance
add column remarks text;

select
students.first_name,
students.Last_name,
attendance.attendance_date,
attendance.attendance_status
from attendance
inner join students
on attendance.student_id = students.student_id;

create table tasks
(
 task_id int primary key auto_increment,
 task_name varchar(100) not null,
 due_date date,
 maximum_marks int not null default 100,
 task_description text
 );
 
 describe tasks;
 
 create table student_tasks
 (
 student_task_id int primary key auto_increment,
 student_id int,
 task_id int,
 marks_obtained int,
 submission_date date,
 submission_status varchar(50),
 remarks text,
 foreign key (student_id)
 references students(student_id),
 foreign key (task_id)
 references tasks(task_id)
 );
 
 describe student_tasks;
 
   SELECT
        student_tasks.student_task_id,
        student_tasks.submission_status,
        student_tasks.marks_obtained,
        student_tasks.submission_date,
        student_tasks.remarks,
        students.first_name,
        students.last_name,
        tasks.task_name,
        tasks.maximum_marks
        FROM student_tasks
        INNER JOIN students ON student_tasks.student_id = students.student_id
        INNER JOIN tasks ON student_tasks.task_id = tasks.task_id
        ORDER BY student_tasks.student_task_id DESC
        
        create table users(
        user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(100),
    full_name VARCHAR(200)
);

INSERT INTO users
(
    username,
    password,
    full_name
)
VALUES
(
    ‘admin’,
    ‘admin123’,
    ‘System Administrator’
);
        