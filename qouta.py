from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException
    
from time import sleep
from datetime import date
from pynput.keyboard import Key, Controller
from urllib.parse import quote
from dotenv import load_dotenv, dotenv_values
import random, os, csv
from dropdown_menu_handler import extract_phone_numbers_from_dropdown, wait_for_toast_to_disappear
 
load_dotenv('.env')

profile_path: str = os.getenv('profile_path')
savetxt = os.getenv('savetxt')
Warning_days = int(os.getenv("Warning_days", 4))
Warning_GB = int(os.getenv("Warning_GB", 30))

firefox_options = webdriver.FirefoxOptions()
firefox_options.add_argument('-profile')
firefox_options.add_argument(profile_path)

driver = webdriver.Firefox(options=firefox_options)

report = ""
actreport = ""
keyboard = Controller()
Seprt = "\n--------------------------------------------"
#Creating Arrays to hold the data from CSVs
nums = []
ITTeam = []



def read_csv(csv_file,data_Array):
    
    # Open the CSV file and read its contents
    with open(csv_file, mode='r') as file:
        csv_reader = csv.reader(file)
        
        # Skip the header row (optional)
        next(csv_reader)
        
        # Iterate over each row and append it to the list
        for row in csv_reader:
            data_Array.append(row)

#logout function
def logoutfun222():

    wait_for_toast_to_disappear(driver)

    dropdown = WebDriverWait(driver, 10).until(
       EC.presence_of_element_located((By.XPATH, "//*[@id='firstHeader']/div/div/div[2]/div[3]/div/div/div[2]/div/span"))
    )
    dropdown.click()
    sleep(0.5)
    logout = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//div[@style='background-color: initial; cursor: pointer; border: 3px solid transparent; height: 2.5rem; display: flex; align-items: center; justify-content: center;']"))
    )
    logout.click()

def logoutfun():
    """
    Simplified version - fails gracefully without crashing
    """
    try:
        wait_for_toast_to_disappear(driver)
        
        # Wait for notifications
        try:
            WebDriverWait(driver, 3).until(
                EC.invisibility_of_element_located((By.CLASS_NAME, "ant-notification-notice"))
            )
        except:
            pass
        
        # Click dropdown
        dropdown = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//*[@id='firstHeader']/div/div/div[2]/div[3]/div/div/div[2]/div/span"))
        )
        
        try:
            sleep(1)
            dropdown.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", dropdown)
        
        sleep(0.5)
        
        # Click logout
        logout = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//div[@style='background-color: initial; cursor: pointer; border: 3px solid transparent; height: 2.5rem; display: flex; align-items: center; justify-content: center;']"))
        )
        
        sleep(0.5)

        try:
            logout.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", logout)
        
        print("✓ Logout successful")
        
    except Exception as e:
        print(f"⚠️ Logout failed: {e}")
        print("Continuing anyway - this won't stop the script")

#send whatsapp function
def sendwhatsapp(phone,message):
    driver.get("https://web.whatsapp.com/send?phone=" + phone + "&text="+ message )
    sleep(14 + round(random.uniform(0.2, 3), 2))
    try:
        send = WebDriverWait(driver, 7.5).until(
        EC.presence_of_element_located((By.XPATH, "/html/body"))
        )
        send.send_keys(Keys.RETURN)
        sleep( 2 + round(random.uniform(0.2, 3), 2))

        print("report sent successfully")
    except Exception as e:
        print("error during sending whatsapp massage: ", e)

def get_serial_number(csv_file, sim_number):
    try:
        with open(csv_file, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['number'] == str(sim_number):
                    return row['SN']
        return "SN number not in reqistered"
    except FileNotFoundError:
        print(f"Error: File '{csv_file}' not found")
        return "SN number not in reqistered"
    except KeyError:
        print("Error: CSV file doesn't have 'number' or 'SN' columns")
        return "SN number not in reqistered"

def data_extractor(driver, num, report, actreport, counter): 
    try:
        #Check if qouta is empty
        sleep(2)
        IsEmpty = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CLASS_NAME, "ant-modal-confirm-content"))
        )
        sleep(2)
        if IsEmpty.text == "Please renew your package to resume the service or you can use Salefny service for 10 EGP to get 5 GB at your original speed valid for 48 hours till you renew your package":
            driver.get("https://my.te.eg/user/login")
            sleep(2)
            #Logout
            logoutfun()
            NowReport = "\n🚨 " + num[0] +" : "+ num[1] +" : Empty Qouta " + Seprt
            print(NowReport)
            report = report + NowReport

            if num[3] == "0":
                actreport = actreport + NowReport

        else:
            # Just Promo popup
            driver.get("https://my.te.eg/user/login")
            sleep(2)
            raise Exception("Intentional crash to continue read data")


    except:
        #Reading Qouta
        qouta = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//*[@id='_bes_window']/main/div/div/div[2]/div[3]/div/div/div[1]/div[2]/div/div/div[1]/div/div[2]/div/div/div/div/div[2]/div[1]/span[1]"))
        )
        qoutaGB = qouta.text.split()[0]
        qoutanum = float(qoutaGB.replace(",", ""))
        
        balance = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//*[@id='_bes_window']/main/div/div/div[2]/div[2]/div/div/div/div/div[2]/div[1]"))
        )
        balance = float(balance.text)

        #if the number is mobile qouta shows in MB instaed of GB
        if num[1][:3] == "015":
            unit = " MB "
        else:
            unit = " GB "

        SN = get_serial_number("serial_number.csv", num)


        if qoutanum < Warning_GB:
            NowReport = f"{counter}. {num} : {SN}\n⚠️ Qouta = {qoutaGB} {unit}"#, Balance = {str(balance)} EGP" 

        else:
            NowReport = f"{counter}. {num} : {SN}\nQouta = {qoutaGB} {unit}"#, Balance = {str(balance)} EGP" 


        print(NowReport)
        report = report + "\n" + NowReport +"\n"

        #Reading Renewal Date
        driver.get("https://my.te.eg/echannel/#/overview")

        sleep(2)
        days = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//*[@id='_bes_window']/main/div/div/div[3]/div[2]/div/div/div/div/div[4]/div/span"))
        )
        #Reading the Cost of plan
        # PlanCost = WebDriverWait(driver, 10).until(
        #     EC.presence_of_element_located((By.XPATH, "//*[@id='_bes_window']/main/div/div/div[3]/div[2]/div/div/div/div/div[3]/div/span[2]/div/div[1]"))
        # )

        # PlanCost = float(PlanCost.text)
        # daynum = int(days.text.split()[3])

        report = report + days.text + Seprt

        driver.back()

        return report, actreport



read_csv("Numbers.csv",nums)
read_csv("Whatsapp.csv",ITTeam)
random.shuffle(ITTeam)

looped_num = []

main_counter = 0
for num in nums:
    try:
        # login
        driver.get("https://my.te.eg/user/login")
        sleep(0.5)

        # Enter phone number
        numbox = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.ID, "login_loginid_input_01"))
        )
        numbox.clear()
        numbox.send_keys(num[1])
        sleep(1)
        numbox.send_keys(Keys.TAB, Keys.ARROW_DOWN, Keys.RETURN)

        # Enter password
        passbox = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "login_password_input_01"))
        )
        passbox.clear()
        passbox.send_keys(num[2], Keys.RETURN)


        # for mobile sims
        # -----------------------------------------------------------------------------------------------------
        # go back to main page from manage page
        

        report, counter = extract_phone_numbers_from_dropdown(driver, data_extractor, report, actreport, main_counter)

        main_counter = counter
         # -----------------------------------------------------------------------------------------------------

    except:
        try:
            # check if quota Empty and the popup did not appear
            IsEmptyMob = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((
                    By.XPATH,
                    "//*[@style='font-size: var(--ec-title-h6); color: rgb(49, 49, 49); "
                    "font-weight: 700; margin-left: 20px; height: 8rem; margin-top: 20px;']"
                ))
            )


        except:
            # skipping if Error happens
            NowReport = "Error in " + num[0] + " " + num[1] + Seprt
            print(NowReport)
            report += "\n" + NowReport

            try:
                driver.get("https://my.te.eg/echannel/#/overview")
                sleep(3)
                logoutfun()
            except:
                print("try recover")





    sleep(1)
    logoutfun()



#Save Report as txt File
if savetxt == "True":
    new_var = date.today()
    file = open(str(new_var)+ " Qouta" + ".txt", 'w', encoding="utf-8") 
    file.write(report) 
    file.close() 

#reformat the report to be added to whatsapp link
creport = quote(report)
cactreport = quote(actreport)

# send report on whatsapp
# driver.get("https://web.whatsapp.com")
# sleep(20)

# for mem in ITTeam:
#     if mem[1]=="0":
#         sendwhatsapp(mem[0],creport)
#     elif cactreport != "":
#         sendwhatsapp(mem[0],cactreport)

driver.quit()
