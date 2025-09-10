import mysql.connector
from flask import Flask, render_template, request, jsonify
from contextlib import contextmanager
import logging
from dotenv import load_dotenv
import os
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

config = {
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'host': os.getenv('DB_HOST'),
    'database': os.getenv('DB_NAME'),
    'autocommit': os.getenv('DB_AUTOCOMMIT') == 'True',
    'charset': os.getenv('DB_CHARSET'),
    'use_unicode': os.getenv('DB_USE_UNICODE') == 'True'
}

def create_citadel_youth_festival_db():
    
    config = {
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD'),
        'host': os.getenv('DB_HOST'),
        'raise_on_warnings': False
    }

    try:
        
        cnx = mysql.connector.connect(**config)
        cursor = cnx.cursor()

        
        cursor.execute("CREATE DATABASE IF NOT EXISTS `Citadel_Youth_Festival_Db` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute("USE `Citadel_Youth_Festival_Db`")

        
        tables = [
            """CREATE TABLE IF NOT EXISTS `AccademicYearMaster` (
              `AccID` INT NOT NULL COMMENT 'Academic ID',
              `AccYearFrom` DATE NULL DEFAULT NULL,
              `AccYearTo` DATE NULL DEFAULT NULL,
              `AccYearName` VARCHAR(45) NULL DEFAULT NULL,
              `IsActive` TINYINT(1) NOT NULL DEFAULT 1 COMMENT 'if 1 it is active, if 0 it is not',
              PRIMARY KEY (`AccID`))
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `CategoryMaster` (
              `CatID` INT NOT NULL,
              `CatName` VARCHAR(45) NULL DEFAULT NULL,
              `Class` VARCHAR(45) NULL,
              PRIMARY KEY (`CatID`))
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `ItemMaster` (
              `ItemID` INT NOT NULL,
              `ItemName` VARCHAR(45) NULL DEFAULT NULL,
              `IsGroup` TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'if 1 it is group, if 0 it is not',
              PRIMARY KEY (`ItemID`))
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `HouseMaster` (
              `HouseID` INT NOT NULL,
              `HouseName` VARCHAR(45) NULL DEFAULT NULL,
              `AccID` INT NULL DEFAULT NULL,
              PRIMARY KEY (`HouseID`),
              INDEX `AccId_idx` (`AccID` ASC),
              CONSTRAINT `AccademicID`
                FOREIGN KEY (`AccID`)
                REFERENCES `AccademicYearMaster` (`AccID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE)
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `ItemDetails` (
              `ItemDetailID` INT NOT NULL AUTO_INCREMENT,
              `ItemID` INT NULL DEFAULT NULL,
              `CatID` INT NULL DEFAULT NULL,
              `AccID` INT NULL DEFAULT NULL,
              PRIMARY KEY (`ItemDetailID`),
              INDEX `ItemID_FK_idx` (`ItemID` ASC),
              INDEX `CatID_FK_idx` (`CatID` ASC),
              INDEX `AccID_FK_idx` (`AccID` ASC),
              CONSTRAINT `ItemID_FK`
                FOREIGN KEY (`ItemID`)
                REFERENCES `ItemMaster` (`ItemID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE,
              CONSTRAINT `CatID_FK`
                FOREIGN KEY (`CatID`)
                REFERENCES `CategoryMaster` (`CatID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE,
              CONSTRAINT `AccID_FK`
                FOREIGN KEY (`AccID`)
                REFERENCES `AccademicYearMaster` (`AccID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE)
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `Student` (
              `AdmNo` INT NOT NULL,
              `StudName` VARCHAR(45) NULL DEFAULT NULL,
              `Class` CHAR(2) NULL DEFAULT NULL,
              `Div` CHAR(1) NULL DEFAULT NULL,
              `HouseID` INT NULL DEFAULT NULL,
              PRIMARY KEY (`AdmNo`),
              INDEX `StudentHouse_FK_idx` (`HouseID` ASC),
              CONSTRAINT `StudentHouse_FK`
                FOREIGN KEY (`HouseID`)
                REFERENCES `HouseMaster` (`HouseID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE)
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `ItemStudMap` (
              `ItemStud_MapID` INT NOT NULL AUTO_INCREMENT,
              `ItemDetailID` INT NULL DEFAULT NULL,
              `AdmNo` INT NULL DEFAULT NULL,
              PRIMARY KEY (`ItemStud_MapID`),
              UNIQUE KEY `unique_student_item` (`ItemDetailID`, `AdmNo`),
              INDEX `StudMapAdmNo_Fk_idx` (`AdmNo` ASC),
              INDEX `StudMap_Itemdetail_Fk_idx` (`ItemDetailID` ASC),
              CONSTRAINT `StudMap_AdmNo_Fk`
                FOREIGN KEY (`AdmNo`)
                REFERENCES `Student` (`AdmNo`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE,
              CONSTRAINT `StudMap_Itemdetail_Fk`
                FOREIGN KEY (`ItemDetailID`)
                REFERENCES `ItemDetails` (`ItemDetailID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE)
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `ItemStudentMark` (
              `idItemStudentMarkID` INT NOT NULL AUTO_INCREMENT,
              `AdmNo` INT NULL DEFAULT NULL,
              `ItemDetailID` INT NULL DEFAULT NULL,
              `Position` CHAR(3) NULL DEFAULT NULL COMMENT 'can only be 1st,2nd or 3rd',
              `PosMark` FLOAT NULL DEFAULT NULL,
              `Grade` CHAR(1) NULL DEFAULT NULL,
              `GradeMark` FLOAT NULL DEFAULT NULL,
              `HouseID` INT NULL DEFAULT NULL,
              `AccID` INT NULL DEFAULT NULL,
              PRIMARY KEY (`idItemStudentMarkID`),
              INDEX `ItemStudMark_House_Fk_idx` (`HouseID` ASC),
              INDEX `ItemStudMark_Academic_Fk_idx` (`AccID` ASC),
              CONSTRAINT `ItemStudMark_House_Fk`
                FOREIGN KEY (`HouseID`)
                REFERENCES `HouseMaster` (`HouseID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE,
              CONSTRAINT `ItemStudMark_Academic_Fk`
                FOREIGN KEY (`AccID`)
                REFERENCES `AccademicYearMaster` (`AccID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE)
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `Totalpoints` (
              `TotalPointsID` INT NOT NULL AUTO_INCREMENT,
              `HouseID` INT NULL DEFAULT NULL,
              `TotalPoints` FLOAT NULL DEFAULT 0 COMMENT 'Once value is inserted,only updation should be possible',
              PRIMARY KEY (`TotalPointsID`),
              UNIQUE KEY `unique_house_points` (`HouseID`),
              INDEX `TotalPoints_House_Fk_idx` (`HouseID` ASC),
              CONSTRAINT `TotalPoints_House_Fk`
                FOREIGN KEY (`HouseID`)
                REFERENCES `HouseMaster` (`HouseID`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE)
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4""",

            """CREATE TABLE IF NOT EXISTS `ItemPostionApprove` (
              `ItemPosAppID` INT NOT NULL AUTO_INCREMENT,
              `ItemStudName` VARCHAR(45) NULL DEFAULT NULL,
              `AdmNo` INT NULL DEFAULT NULL,
              `IsApproved` TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'if 1 it is approved, if 0 it is not',
              PRIMARY KEY (`ItemPosAppID`),
              INDEX `ItemPosApp_AdmNO_Fk_idx` (`AdmNo` ASC),
              CONSTRAINT `ItemPosApp_AdmNO_Fk`
                FOREIGN KEY (`AdmNo`)
                REFERENCES `Student` (`AdmNo`)
                ON DELETE NO ACTION
                ON UPDATE CASCADE)
            ENGINE = InnoDB DEFAULT CHARSET=utf8mb4
            ALTER TABLE ItemStudentMark MODIFY COLUMN idItemStudentMarkID INT NOT NULL AUTO_INCREMENT;
            ALTER TABLE ItemPostionApprove MODIFY COLUMN ItemPosAppID INT NOT NULL AUTO_INCREMENT;"""
        ]

        
        for table in tables:
            cursor.execute(table)

        
        cursor.execute("DROP VIEW IF EXISTS `TotalPointsView`")
        cursor.execute("""CREATE VIEW `TotalPointsView` AS
                         SELECT HouseID as House, TotalPoints from Totalpoints""")

        cnx.commit()
        logger.info("Database and tables created successfully!")

    except mysql.connector.Error as err:
        logger.error(f"Database creation error: {err}")
    finally:
        if cnx.is_connected():
            cursor.close()
            cnx.close()


app = Flask(__name__)


config = {
    'user': 'root',
    'password': 'root',
    'host': 'localhost',
    'database': 'Citadel_Youth_Festival_Db',
    'autocommit': False,
    'charset': 'utf8mb4',
    'use_unicode': True
}

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    cnx = None
    try:
        cnx = mysql.connector.connect(**config)
        yield cnx
    except mysql.connector.Error as err:
        logger.error(f"Database connection error: {err}")
        if cnx:
            cnx.rollback()
        raise
    finally:
        if cnx and cnx.is_connected():
            cnx.close()

@app.route('/')
def index():
    """Dashboard showing category results and house rankings"""
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor(dictionary=True)
            
            
            category_query = """
            SELECT 
                cm.CatName,
                im.ItemName,
                sm.Position,
                s.StudName,
                h.HouseName
            FROM CategoryMaster cm
            JOIN ItemDetails id ON cm.CatID = id.CatID
            JOIN ItemMaster im ON id.ItemID = im.ItemID
            JOIN ItemStudMap ism ON id.ItemDetailID = ism.ItemDetailID
            JOIN Student s ON ism.AdmNo = s.AdmNo
            JOIN HouseMaster h ON s.HouseID = h.HouseID
            JOIN ItemStudentMark sm ON s.AdmNo = sm.AdmNo AND sm.ItemDetailID = ism.ItemDetailID
            JOIN ItemPostionApprove ipa ON ipa.AdmNo = s.AdmNo AND ipa.IsApproved = 1
            WHERE sm.Position IN ('1', '2', '3')
            ORDER BY cm.CatName, im.ItemName, sm.Position
            """
            
            cursor.execute(category_query)
            results = cursor.fetchall()
            
            
            house_query = """
            SELECT 
                h.HouseName,
                COALESCE(tp.TotalPoints, 0) AS TotalPoints
            FROM HouseMaster h
            LEFT JOIN Totalpoints tp ON h.HouseID = tp.HouseID
            ORDER BY TotalPoints DESC
            """
            
            cursor.execute(house_query)
            house_rankings = cursor.fetchall()
            
            
            categories = {}
            for result in results:
                cat_name = result['CatName']
                item_name = result['ItemName']
                
                if cat_name not in categories:
                    categories[cat_name] = {}
                
                if item_name not in categories[cat_name]:
                    categories[cat_name][item_name] = {}
                
                categories[cat_name][item_name][result['Position']] = {
                    'student': result['StudName'],
                    'house': result['HouseName']
                }
            
            return render_template('dashboard.html', 
                                 categories=categories, 
                                 house_rankings=house_rankings)
            
    except Exception as e:
        logger.error(f"Error loading dashboard: {str(e)}")
        return render_template('error.html', error_message="Unable to load dashboard"), 500


@app.route('/admin/studmapping', methods=['GET', 'POST'])
def studmapping():
    if request.method == 'POST':
        try:
            data = request.json
            
            
            required_fields = ['item', 'admNo', 'studName', 'house', 'category']
            for field in required_fields:
                if not data.get(field):
                    return jsonify({'status': 'error', 'message': f'Missing required field: {field}'}), 400

            item_id = int(data['item'])
            adm_no = int(data['admNo'])
            stud_name = str(data['studName']).strip()
            house_id = int(data['house'])
            category_id = int(data['category'])

            
            if adm_no <= 0:
                return jsonify({'status': 'error', 'message': 'Invalid admission number'}), 400
            
            if len(stud_name) < 2:
                return jsonify({'status': 'error', 'message': 'Student name must be at least 2 characters'}), 400

            with get_db_connection() as cnx:
                cursor = cnx.cursor(dictionary=True)

                
                cursor.execute("""
                    SELECT ItemDetailID FROM ItemDetails
                    WHERE ItemID=%s AND CatID=%s
                    LIMIT 1
                """, (item_id, category_id))
                item_detail = cursor.fetchone()
                
                if not item_detail:
                    return jsonify({'status': 'error', 'message': 'Invalid Item or Category selection'}), 400
                
                item_detail_id = item_detail['ItemDetailID']

                
                cursor.execute("SELECT AdmNo, StudName FROM Student WHERE AdmNo = %s", (adm_no,))
                existing_student = cursor.fetchone()
                
                if existing_student is None:
                    cursor.execute("INSERT INTO Student (AdmNo, StudName, HouseID) VALUES (%s, %s, %s)", 
                                 (adm_no, stud_name, house_id))
                    logger.info(f"Created new student: {adm_no} - {stud_name}")
                else:
                    
                    if existing_student['StudName'] != stud_name:
                        cursor.execute("UPDATE Student SET StudName=%s, HouseID=%s WHERE AdmNo=%s", 
                                     (stud_name, house_id, adm_no))
                        logger.info(f"Updated student: {adm_no} - {stud_name}")

                
                cursor.execute("SELECT ItemStud_MapID FROM ItemStudMap WHERE ItemDetailID=%s AND AdmNo=%s", 
                             (item_detail_id, adm_no))
                if cursor.fetchone():
                    return jsonify({'status': 'error', 'message': 'Student already registered for this event!'}), 400

                
                cursor.execute("INSERT INTO ItemStudMap (ItemDetailID, AdmNo) VALUES (%s, %s)", 
                             (item_detail_id, adm_no))
                
                cnx.commit()
                logger.info(f"Successfully mapped student {adm_no} to item detail {item_detail_id}")

                return jsonify({'status': 'success', 'message': 'Student mapping added successfully!'})

        except ValueError as e:
            return jsonify({'status': 'error', 'message': 'Invalid data format provided'}), 400
        except mysql.connector.IntegrityError as e:
            if 'Duplicate entry' in str(e):
                return jsonify({'status': 'error', 'message': 'Student already registered for this event!'}), 400
            return jsonify({'status': 'error', 'message': 'Database integrity error'}), 500
        except Exception as e:
            logger.error(f"Unexpected error in studmapping: {str(e)}")
            return jsonify({'status': 'error', 'message': 'An unexpected error occurred'}), 500

    
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor(dictionary=True)

            cursor.execute("SELECT ItemID, ItemName, IsGroup FROM ItemMaster ORDER BY ItemName")
            items = cursor.fetchall()
            
            cursor.execute("SELECT HouseID, HouseName FROM HouseMaster ORDER BY HouseName")
            houses = cursor.fetchall()
            
            cursor.execute("SELECT CatID, CatName, Class FROM CategoryMaster ORDER BY CatName")
            categories = cursor.fetchall()

            
            if not items:
                logger.warning("No items found in ItemMaster")
            if not houses:
                logger.warning("No houses found in HouseMaster")
            if not categories:
                logger.warning("No categories found in CategoryMaster")

            return render_template('studmapping.html', items=items, houses=houses, categories=categories)

    except Exception as e:
        logger.error(f"Error loading studmapping page: {str(e)}")
        return render_template('error.html', error_message="Unable to load data"), 500

@app.route('/admin/mappings')
def view_mappings():
    """View all current student mappings with performance data"""
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor(dictionary=True)

            query = """
                       SELECT 
                           ism.ItemStud_MapID,
                           s.AdmNo,
                           s.StudName,
                           h.HouseName,
                           im.ItemName,
                           cm.CatName,
                           sm.Position,
                           sm.PosMark as Mark,
                           sm.Grade,
                           CASE 
                               WHEN ipa.IsApproved = 1 THEN 1
                               WHEN ipa.IsApproved = 0 THEN -1
                               ELSE 0 
                           END as IsApproved
                       FROM ItemStudMap ism
                       JOIN Student s ON ism.AdmNo = s.AdmNo
                       JOIN HouseMaster h ON s.HouseID = h.HouseID
                       JOIN ItemDetails id ON ism.ItemDetailID = id.ItemDetailID
                       JOIN ItemMaster im ON id.ItemID = im.ItemID
                       JOIN CategoryMaster cm ON id.CatID = cm.CatID
                       LEFT JOIN ItemStudentMark sm ON sm.AdmNo = ism.AdmNo AND sm.ItemDetailID = ism.ItemDetailID
                       LEFT JOIN ItemPostionApprove ipa ON ipa.AdmNo = ism.AdmNo
                       ORDER BY ism.ItemStud_MapID DESC
                   """

            
            cursor.execute(query)
            mappings = cursor.fetchall()

            return render_template('view_mappings.html', mappings=mappings)

    except Exception as e:
        logger.error(f"Error loading mappings: {str(e)}")
        return render_template('error.html', error_message="Unable to load mappings"), 500
    
@app.route('/admin/mapping/delete/<int:mapping_id>', methods=['DELETE'])
def delete_mapping(mapping_id):
    """Delete a student mapping"""
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor()

            
            cursor.execute("SELECT ItemStud_MapID FROM ItemStudMap WHERE ItemStud_MapID = %s", (mapping_id,))
            if not cursor.fetchone():
                return jsonify({'status': 'error', 'message': 'Mapping not found'}), 404

            
            cursor.execute("DELETE FROM ItemStudMap WHERE ItemStud_MapID = %s", (mapping_id,))
            cnx.commit()

            logger.info(f"Deleted mapping {mapping_id}")
            return jsonify({'status': 'success', 'message': 'Mapping deleted successfully'})

    except Exception as e:
        logger.error(f"Error deleting mapping {mapping_id}: {str(e)}")
        return jsonify({'status': 'error', 'message': 'Failed to delete mapping'}), 500

@app.route('/admin/student_position', methods=['GET', 'POST'])
def student_position():
    if request.method == 'POST':
        try:
            data = request.json
            
            
            required_fields = ['category', 'item', 'studName', 'position', 'mark', 'grade']
            for field in required_fields:
                if not data.get(field):
                    return jsonify({'status': 'error', 'message': f'Missing required field: {field}'}), 400

            category_id = int(data['category'])
            item_id = int(data['item'])
            student_name = str(data['studName']).strip()
            position = int(data['position'])
            mark = float(data['mark'])
            grade = str(data['grade']).strip()

            
            if len(student_name) < 2:
                return jsonify({'status': 'error', 'message': 'Student name must be at least 2 characters'}), 400
            
            if mark < 0 or mark > 100:
                return jsonify({'status': 'error', 'message': 'Mark must be between 0 and 100'}), 400

            with get_db_connection() as cnx:
                cursor = cnx.cursor()

                
                cursor.execute("SELECT AdmNo, HouseID FROM Student WHERE StudName = %s LIMIT 1", (student_name,))
                student = cursor.fetchone()
                
                if not student:
                    return jsonify({'status': 'error', 'message': 'Student not found. Please select from existing students.'}), 400
                
                adm_no, house_id = student

                
                cursor.execute("""
                    SELECT ItemDetailID FROM ItemDetails 
                    WHERE ItemID=%s AND CatID=%s LIMIT 1
                """, (item_id, category_id))
                item_detail = cursor.fetchone()
                
                if not item_detail:
                    return jsonify({'status': 'error', 'message': 'Invalid Item and Category combination'}), 400
                
                item_detail_id = item_detail[0]

                
                cursor.execute("""
                    SELECT COUNT(*) FROM ItemStudMap ism
                    JOIN ItemDetails id ON ism.ItemDetailID = id.ItemDetailID
                    WHERE id.ItemID=%s AND id.CatID=%s
                """, (item_id, category_id))
                total_participants = cursor.fetchone()[0]

                if position < 1 or position > total_participants:
                    return jsonify({'status': 'error', 'message': f'Position must be between 1 and {total_participants} (total participants)'}), 400

                
                cursor.execute("""
                    SELECT idItemStudentMarkID FROM ItemStudentMark 
                    WHERE AdmNo=%s AND ItemDetailID=%s
                """, (adm_no, item_detail_id))
                if cursor.fetchone():
                    return jsonify({'status': 'error', 'message': 'Mark record already exists for this student and event!'}), 400

                
                cursor.execute("SELECT AccID FROM AccademicYearMaster WHERE IsActive = 1 LIMIT 1")
                acc_result = cursor.fetchone()
                acc_id = acc_result[0] if acc_result else 1

                
                cursor.execute("""
                    INSERT INTO ItemStudentMark (AdmNo, ItemDetailID, Position, PosMark, Grade, GradeMark, HouseID, AccID) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (adm_no, item_detail_id, position, mark, grade, mark, house_id, acc_id))

                cnx.commit()
                logger.info(f"Added position record for student {adm_no}: Position {position}, Mark {mark}, Grade {grade}")

                return jsonify({'status': 'success', 'message': 'Position record added successfully!'})

        except ValueError as e:
            return jsonify({'status': 'error', 'message': 'Invalid data format provided'}), 400
        except Exception as e:
            logger.error(f"Error in student_position: {str(e)}")
            return jsonify({'status': 'error', 'message': 'An unexpected error occurred'}), 500

    
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor(dictionary=True)

            cursor.execute("SELECT CatID, CatName, Class FROM CategoryMaster ORDER BY CatName")
            categories = cursor.fetchall()
            
            cursor.execute("SELECT ItemID, ItemName, IsGroup FROM ItemMaster ORDER BY ItemName")
            items = cursor.fetchall()

            grades = ['A', 'B', 'C', 'D', 'E', 'F']

            return render_template('student_position.html', categories=categories, items=items, grades=grades)

    except Exception as e:
        logger.error(f"Error loading student_position page: {str(e)}")
        return render_template('error.html', error_message="Unable to load page"), 500


@app.route('/api/students/autocomplete')
def student_autocomplete():
    try:
        search_term = request.args.get('term', '')
        
        with get_db_connection() as cnx:
            cursor = cnx.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT DISTINCT s.StudName, h.HouseName 
                FROM Student s 
                JOIN HouseMaster h ON s.HouseID = h.HouseID
                WHERE s.StudName LIKE %s 
                ORDER BY s.StudName 
                LIMIT 10
            """, (f'%{search_term}%',))
            
            students = cursor.fetchall()
            
            results = [{'value': student['StudName'], 'label': f"{student['StudName']} ({student['HouseName']})"} for student in students]
            
            return jsonify(results)
            
    except Exception as e:
        logger.error(f"Error in student autocomplete: {str(e)}")
        return jsonify([])


@app.route('/api/participants/count')
def get_participant_count():
    try:
        item_id = request.args.get('item_id')
        category_id = request.args.get('category_id')
        
        if not item_id or not category_id:
            return jsonify({'count': 0})
            
        with get_db_connection() as cnx:
            cursor = cnx.cursor()
            
            cursor.execute("""
                SELECT COUNT(*) FROM ItemStudMap ism
                JOIN ItemDetails id ON ism.ItemDetailID = id.ItemDetailID
                WHERE id.ItemID=%s AND id.CatID=%s
            """, (item_id, category_id))
            
            count = cursor.fetchone()[0]
            
            return jsonify({'count': count})
            
    except Exception as e:
        logger.error(f"Error getting participant count: {str(e)}")
        return jsonify({'count': 0})


@app.route('/api/student/house')
def get_student_house():
    try:
        student_name = request.args.get('name', '')
        
        with get_db_connection() as cnx:
            cursor = cnx.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT h.HouseName 
                FROM Student s 
                JOIN HouseMaster h ON s.HouseID = h.HouseID
                WHERE s.StudName = %s LIMIT 1
            """, (student_name,))
            
            result = cursor.fetchone()
            
            if result:
                return jsonify({'house': result['HouseName']})
            else:
                return jsonify({'house': ''})
                
    except Exception as e:
        logger.error(f"Error getting student house: {str(e)}")
        return jsonify({'house': ''})

@app.route('/admin/approve/<int:mapping_id>', methods=['POST'])
def approve_mapping(mapping_id):
    """Approve a student mapping and assign points"""
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor()

            
            cursor.execute("""
                SELECT ism.AdmNo, s.HouseID, pos.Position, pos.idItemStudentMarkID
                FROM ItemStudMap ism
                JOIN Student s ON ism.AdmNo = s.AdmNo
                LEFT JOIN ItemStudentMark pos ON ism.AdmNo = pos.AdmNo AND ism.ItemDetailID = pos.ItemDetailID
                WHERE ism.ItemStud_MapID = %s
            """, (mapping_id,))
            
            result = cursor.fetchone()
            if not result:
                return jsonify({'status': 'error', 'message': 'Mapping not found'}), 404
            
            adm_no, house_id, position, mark_id = result

            
            cursor.execute("""
                SELECT ItemPosAppID FROM ItemPostionApprove 
                WHERE AdmNo = %s AND IsApproved = 1
            """, (adm_no,))
            if cursor.fetchone():
                return jsonify({'status': 'error', 'message': 'Position already approved for this student'}), 400

            
            points = 0
            if position and position in ('1', '2', '3'):
                if position == '1':
                    points = 5
                elif position == '2':
                    points = 3
                elif position == '3':
                    points = 1

            
            cursor.execute("SELECT StudName FROM Student WHERE AdmNo = %s", (adm_no,))
            student_name_result = cursor.fetchone()
            if not student_name_result:
                return jsonify({'status': 'error', 'message': 'Student not found'}), 404
            
            student_name = student_name_result[0]

            
            cursor.execute("SELECT AccID FROM AccademicYearMaster WHERE IsActive = 1 LIMIT 1")
            acc_result = cursor.fetchone()
            acc_id = acc_result[0] if acc_result else 1

            
            cursor.execute("""
                INSERT INTO ItemPostionApprove (ItemStudName, AdmNo, IsApproved) 
                VALUES (%s, %s, 1)
            """, (student_name, adm_no))

            
            
            if points > 0:
                cursor.execute("""
                    INSERT INTO Totalpoints (HouseID, TotalPoints) 
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE TotalPoints = TotalPoints + VALUES(TotalPoints)
                """, (house_id, points))

            cnx.commit()
            logger.info(f"Approved mapping {mapping_id} for student {adm_no}, added {points} points to house {house_id}")

            return jsonify({
                'status': 'success',
                'message': f'Mapping approved successfully!',
                'points': points
            })

    except Exception as e:
        logger.error(f"Error approving mapping {mapping_id}: {str(e)}")
        return jsonify({'status': 'error', 'message': 'Failed to approve mapping'}), 500
    
@app.route('/admin/deny/<int:mapping_id>', methods=['POST'])
def deny_mapping(mapping_id):
    """Deny a student mapping"""
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor()

            
            cursor.execute("""
                SELECT ism.AdmNo
                FROM ItemStudMap ism
                WHERE ism.ItemStud_MapID = %s
            """, (mapping_id,))
            
            result = cursor.fetchone()
            if not result:
                return jsonify({'status': 'error', 'message': 'Mapping not found'}), 404
            
            adm_no = result[0]

            
            cursor.execute("SELECT StudName FROM Student WHERE AdmNo = %s", (adm_no,))
            student_name_result = cursor.fetchone()
            if not student_name_result:
                return jsonify({'status': 'error', 'message': 'Student not found'}), 404
            
            student_name = student_name_result[0]

            
            cursor.execute("""
                SELECT ItemPosAppID FROM ItemPostionApprove 
                WHERE AdmNo = %s
            """, (adm_no,))
            
            existing = cursor.fetchone()
            
            if existing:
                
                cursor.execute("""
                    UPDATE ItemPostionApprove 
                    SET IsApproved = 0 
                    WHERE AdmNo = %s
                """, (adm_no,))
            else:
                
                cursor.execute("""
                    INSERT INTO ItemPostionApprove (ItemStudName, AdmNo, IsApproved) 
                    VALUES (%s, %s, 0)
                """, (student_name, adm_no))

            cnx.commit()
            logger.info(f"Denied mapping {mapping_id} for student {adm_no}")

            return jsonify({
                'status': 'success',
                'message': 'Mapping denied successfully!'
            })

    except Exception as e:
        logger.error(f"Error denying mapping {mapping_id}: {str(e)}")
        return jsonify({'status': 'error', 'message': 'Failed to deny mapping'}), 500

@app.route('/mappings')
def public_mappings():
    """Public view of approved student mappings"""
    try:
        with get_db_connection() as cnx:
            cursor = cnx.cursor(dictionary=True)

            query = """
            SELECT 
                s.AdmNo,
                s.StudName,
                h.HouseName,
                im.ItemName,
                cm.CatName,
                sm.Position,
                sm.PosMark as Mark,
                sm.Grade
            FROM ItemStudMap ism
            JOIN Student s ON ism.AdmNo = s.AdmNo
            JOIN HouseMaster h ON s.HouseID = h.HouseID
            JOIN ItemDetails id ON ism.ItemDetailID = id.ItemDetailID
            JOIN ItemMaster im ON id.ItemID = im.ItemID
            JOIN CategoryMaster cm ON id.CatID = cm.CatID
            JOIN ItemStudentMark sm ON sm.AdmNo = s.AdmNo AND sm.ItemDetailID = ism.ItemDetailID
            JOIN ItemPostionApprove ipa ON ipa.AdmNo = s.AdmNo AND ipa.IsApproved = 1
            ORDER BY sm.Position ASC, s.AdmNo ASC
            """
            
            cursor.execute(query)
            mappings = cursor.fetchall()
            
            logger.info(f"Loaded {len(mappings)} approved mappings for public view")
            return render_template('public_mappings.html', mappings=mappings)

    except Exception as e:
        logger.error(f"Error loading public mappings: {str(e)}")
        return render_template('error.html', error_message="Unable to load mappings"), 500

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error_message="Page not found"), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', error_message="Internal server error"), 500

if __name__ == '__main__':
    
    create_citadel_youth_festival_db()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
