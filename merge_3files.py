import pandas as pd
import numpy as np

print("🔗 รวม 3 ไฟล์เป็นไฟล์เดียว")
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
print("🔄 เริ่มการรวมไฟล์")

# เริ่มจากไฟล์คอมพิวเตอร์เป็นฐาน
merged_df = computer_df.copy()
print(f"\n1️⃣ เริ่มต้นด้วยไฟล์คอมพิวเตอร์: {len(merged_df)} โรงเรียน")

# รวมข้อมูลนักเรียน
print("\n2️⃣ รวมข้อมูลนักเรียน...")
# จับคู่ตามชื่อโรงเรียน
student_selected = student_df[['school', 'school_ID', 'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'Total']].copy()

# ทำความสะอาดชื่อโรงเรียนเพื่อให้จับคู่ได้ดี
merged_df['school_clean'] = merged_df['school'].str.strip()
student_selected['school_clean'] = student_selected['school'].str.strip()

# รวมข้อมูล
merged_df = merged_df.merge(
    student_selected[['school_clean', 'school_ID', 'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'Total']], 
    on='school_clean', 
    how='left'
)

# นับโรงเรียนที่จับคู่ได้
student_matched = merged_df['school_ID'].notna().sum()
print(f"   • จับคู่ได้: {student_matched} โรงเรียน")
print(f"   • จับคู่ไม่ได้: {len(merged_df) - student_matched} โรงเรียน")

# รวมข้อมูลที่อยู่
print("\n3️⃣ รวมข้อมูลที่อยู่โรงเรียน...")
# เลือกคอลัมน์สำคัญจากไฟล์ที่อยู่
address_selected = address_df[['School', 'Addresss', 'Tumbon', 'Province', 'Postoff', 'Tel', 'Email', 'Latitude', 'Longitude']].copy()
address_selected['school_clean'] = address_selected['School'].str.strip()

# รวมข้อมูล
merged_df = merged_df.merge(
    address_selected[['school_clean', 'Addresss', 'Tumbon', 'Province', 'Postoff', 'Tel', 'Email', 'Latitude', 'Longitude']], 
    on='school_clean', 
    how='left'
)

# นับโรงเรียนที่จับคู่ได้
address_matched = merged_df['Addresss'].notna().sum()
print(f"   • จับคู่ได้: {address_matched} โรงเรียน")
print(f"   • จับคู่ไม่ได้: {len(merged_df) - address_matched} โรงเรียน")

print("\n" + "="*60)
print("🔧 จัดระเบียบข้อมูล")

# ลบคอลัมน์ที่ไม่ต้องการ
merged_df = merged_df.drop('school_clean', axis=1)

# เรียงลำดับคอลัมน์ให้เป็นระเบียบ
column_order = [
    'Year_Edu', 'District', 'school', 'school_ID',
    'computer_Pri', 
    'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'Total',
    'Addresss', 'Tumbon', 'Province', 'Postoff', 'Tel', 'Email',
    'Latitude', 'Longitude'
]

# จัดเรียงคอลัมน์ตามลำดับที่กำหนด (เฉพาะที่มี)
available_columns = [col for col in column_order if col in merged_df.columns]
other_columns = [col for col in merged_df.columns if col not in column_order]
final_columns = available_columns + other_columns

merged_df = merged_df[final_columns]

print(f"   • คอลัมน์ทั้งหมด: {len(merged_df.columns)} คอลัมน์")
print("   • คอลัมน์หลัก:", list(merged_df.columns))

print("\n" + "="*60)
print("📊 สถิติข้อมูลที่รวมแล้ว")

print(f"📋 ข้อมูลรวม:")
print(f"   • จำนวนโรงเรียนทั้งหมด: {len(merged_df)} โรงเรียน")
print(f"   • โรงเรียนที่มีข้อมูลคอมพิวเตอร์: {len(merged_df)} โรงเรียน (100%)")
print(f"   • โรงเรียนที่มีข้อมูลนักเรียน: {student_matched} โรงเรียน ({student_matched/len(merged_df)*100:.1f}%)")
print(f"   • โรงเรียนที่มีข้อมูลที่อยู่: {address_matched} โรงเรียน ({address_matched/len(merged_df)*100:.1f}%)")

# สรุปข้อมูลตามเขต
print(f"\n📍 สรุปตามเขต:")
district_summary = merged_df.groupby('District').agg({
    'school': 'count',
    'computer_Pri': 'sum',
    'Total': lambda x: x.sum() if x.notna().any() else 0
}).round(0)
district_summary.columns = ['จำนวนโรงเรียน', 'คอมพิวเตอร์รวม', 'นักเรียนรวม']

print("เขตที่มีโรงเรียนมากที่สุด 10 อันดับแรก:")
top_districts = district_summary.sort_values('จำนวนโรงเรียน', ascending=False).head(10)
for district, data in top_districts.iterrows():
    print(f"   • {district}: {int(data['จำนวนโรงเรียน'])} โรงเรียน, {int(data['คอมพิวเตอร์รวม'])} คอมพิวเตอร์, {int(data['นักเรียนรวม'])} คน")

print("\n" + "="*60)
print("💾 บันทึกไฟล์รวม")

# บันทึกไฟล์รวม
merged_df.to_csv('bangkok_schools_merged.csv', index=False, encoding='utf-8-sig')

print("✅ บันทึกไฟล์ 'bangkok_schools_merged.csv' เรียบร้อยแล้ว")
print(f"   • จำนวนแถว: {len(merged_df)} แถว")
print(f"   • จำนวนคอลัมน์: {len(merged_df.columns)} คอลัมน์")

# แสดงตัวอย่างข้อมูล 5 แถวแรก
print(f"\n📋 ตัวอย่างข้อมูล 5 แถวแรก:")
print(merged_df[['District', 'school', 'computer_Pri', 'Total', 'Addresss']].head().to_string(index=False))

print("\n" + "="*60)
print("🎉 การรวมไฟล์เสร็จสิ้น!")
print("📁 ไฟล์ผลลัพธ์: bangkok_schools_merged.csv")
print("📝 ไฟล์นี้รวมข้อมูลจาก 3 ไฟล์: คอมพิวเตอร์ + นักเรียน + ที่อยู่")
print("🔄 เรียงลำดับตามเขต A-Z → ชื่อโรงเรียน A-Z")