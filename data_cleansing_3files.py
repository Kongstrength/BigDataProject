import pandas as pd
import numpy as np

print("🧹 เริ่มต้นการทำ Data Cleansing สำหรับ 3 ไฟล์")
print("="*60)

# อ่านไฟล์หลัก (คอมพิวเตอร์) ที่เรียงลำดับแล้ว
print("📂 กำลังอ่านไฟล์คอมพิวเตอร์ (ไฟล์หลัก)...")
computer_df = pd.read_csv('จำนวณคอมพิวเตอร์_sorted_by_district.csv', encoding='utf-8-sig')
print(f"   • จำนวนโรงเรียนในไฟล์คอมพิวเตอร์: {len(computer_df)} โรงเรียน")

# อ่านไฟล์นักเรียน
print("\n📂 กำลังอ่านไฟล์นักเรียน...")
student_df = pd.read_csv('total_student.csv', encoding='utf-8-sig')
print(f"   • จำนวนโรงเรียนในไฟล์นักเรียน: {len(student_df)} โรงเรียน")

# อ่านไฟล์ที่อยู่โรงเรียน
print("\n📂 กำลังอ่านไฟล์ที่อยู่โรงเรียน...")
address_df = pd.read_csv('total_schooladdress.csv', encoding='utf-8-sig')
print(f"   • จำนวนโรงเรียนในไฟล์ที่อยู่: {len(address_df)} โรงเรียน")

print("\n" + "="*60)
print("🔍 วิเคราะห์ความสอดคล้องของข้อมูล")

# ดึงรายชื่อโรงเรียนจากแต่ละไฟล์
computer_schools = set(computer_df['school'].str.strip().unique())
student_schools = set(student_df['school'].str.strip().unique())
address_schools = set(address_df['School'].str.strip().unique())

print(f"   • โรงเรียนในไฟล์คอมพิวเตอร์: {len(computer_schools)} โรงเรียน")
print(f"   • โรงเรียนในไฟล์นักเรียน: {len(student_schools)} โรงเรียน")
print(f"   • โรงเรียนในไฟล์ที่อยู่: {len(address_schools)} โรงเรียน")

# หาโรงเรียนที่มีทั้ง 3 ไฟล์
common_schools = computer_schools.intersection(student_schools).intersection(address_schools)
print(f"\n✅ โรงเรียนที่มีข้อมูลครบทั้ง 3 ไฟล์: {len(common_schools)} โรงเรียน")

# หาโรงเรียนที่ขาดข้อมูล
missing_in_student = computer_schools - student_schools
missing_in_address = computer_schools - address_schools
missing_in_computer = student_schools - computer_schools

print(f"\n⚠️  โรงเรียนที่ไม่มีในไฟล์นักเรียน: {len(missing_in_student)} โรงเรียน")
if missing_in_student:
    for school in sorted(list(missing_in_student))[:5]:  # แสดง 5 ตัวอย่างแรก
        print(f"      - {school}")
    if len(missing_in_student) > 5:
        print(f"      ... และอีก {len(missing_in_student) - 5} โรงเรียน")

print(f"\n⚠️  โรงเรียนที่ไม่มีในไฟล์ที่อยู่: {len(missing_in_address)} โรงเรียน")
if missing_in_address:
    for school in sorted(list(missing_in_address))[:5]:  # แสดง 5 ตัวอย่างแรก
        print(f"      - {school}")
    if len(missing_in_address) > 5:
        print(f"      ... และอีก {len(missing_in_address) - 5} โรงเรียน")

print("\n" + "="*60)
print("🔧 เริ่มต้นการทำ Data Cleansing")

# 1. ทำ cleansing ไฟล์นักเรียน
print("\n📋 1. ทำ cleansing ไฟล์นักเรียน...")

# กรองเฉพาะโรงเรียนที่มีในไฟล์คอมพิวเตอร์
student_cleaned = student_df[student_df['school'].str.strip().isin(computer_schools)].copy()

# เรียงลำดับตามไฟล์คอมพิวเตอร์
school_order = computer_df[['District', 'school']].copy()
school_order['school'] = school_order['school'].str.strip()

# เพิ่มข้อมูลเขตลงในไฟล์นักเรียน
student_cleaned = student_cleaned.merge(
    school_order[['school', 'District']], 
    left_on=student_cleaned['school'].str.strip(), 
    right_on='school',
    how='left'
)

# เรียงลำดับตามเขต A-Z แล้วตามชื่อโรงเรียน A-Z
student_cleaned = student_cleaned.sort_values(['District', 'school_y']).reset_index(drop=True)

# เลือกเฉพาะคอลัมน์ที่ต้องการ
student_final = student_cleaned[['dist', 'school_ID', 'Year_Edu', 'school_x', 'District', 'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'Total']].copy()
student_final.rename(columns={'school_x': 'school'}, inplace=True)

print(f"   • จำนวนโรงเรียนหลังจาก cleansing: {len(student_final)}")

# 2. ทำ cleansing ไฟล์ที่อยู่
print("\n🏠 2. ทำ cleansing ไฟล์ที่อยู่...")

# กรองเฉพาะโรงเรียนที่มีในไฟล์คอมพิวเตอร์
address_cleaned = address_df[address_df['School'].str.strip().isin(computer_schools)].copy()

# เพิ่มข้อมูลเขตจากไฟล์คอมพิวเตอร์
address_cleaned = address_cleaned.merge(
    school_order[['school', 'District']], 
    left_on=address_cleaned['School'].str.strip(), 
    right_on='school',
    how='left'
)

# เรียงลำดับตามเขต A-Z แล้วตามชื่อโรงเรียน A-Z
address_cleaned = address_cleaned.sort_values(['District', 'school']).reset_index(drop=True)

# เลือกคอลัมน์ที่สำคัญ
address_final = address_cleaned[[
    'Year_edu', 'School_ID', 'School', 'District', 'Addresss', 'Tumbon', 
    'Province', 'Postoff', 'Tel', 'Fax', 'Email', 'Website', 
    'Class_Open', 'Latitude', 'Longitude'
]].copy()

print(f"   • จำนวนโรงเรียนหลังจาก cleansing: {len(address_final)}")

print("\n" + "="*60)
print("💾 บันทึกไฟล์ที่ทำ cleansing แล้ว")

# บันทึกไฟล์ที่ทำ cleansing แล้ว
computer_df.to_csv('computer_cleaned.csv', index=False, encoding='utf-8-sig')
student_final.to_csv('student_cleaned.csv', index=False, encoding='utf-8-sig')
address_final.to_csv('address_cleaned.csv', index=False, encoding='utf-8-sig')

print("✅ บันทึกไฟล์เรียบร้อยแล้ว:")
print("   • computer_cleaned.csv")
print("   • student_cleaned.csv")
print("   • address_cleaned.csv")

print("\n📊 สรุปผลการทำ Data Cleansing:")
print(f"   • โรงเรียนในไฟล์คอมพิวเตอร์: {len(computer_df)} โรงเรียน")
print(f"   • โรงเรียนในไฟล์นักเรียน: {len(student_final)} โรงเรียน")
print(f"   • โรงเรียนในไฟล์ที่อยู่: {len(address_final)} โรงเรียน")
print(f"   • ความสอดคล้องข้อมูล: {len(common_schools)}/{len(computer_schools)} โรงเรียน ({len(common_schools)/len(computer_schools)*100:.1f}%)")

print("\n🎯 การเรียงลำดับ: เขต A-Z → ชื่อโรงเรียน A-Z")
print("🔄 เขตที่มีโรงเรียนมากที่สุด 5 อันดับแรก:")

district_counts = computer_df['District'].value_counts().head()
for i, (district, count) in enumerate(district_counts.items(), 1):
    print(f"   {i}. {district}: {count} โรงเรียน")

print("\n" + "="*60)
print("🎉 Data Cleansing เสร็จสิ้น!")