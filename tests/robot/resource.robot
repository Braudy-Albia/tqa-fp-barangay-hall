*** Settings ***
Documentation     Shared settings and user keywords for the Barangay Certificate Request System UI tests.
Library           SeleniumLibrary
Library           Collections
Resource          secrets.robot

*** Variables ***
${BASE_URL}       http://localhost:5000
${BROWSER}        chrome
${RESIDENT}       resident1
${SECRETARY}      secretary

*** Keywords ***
Open App
    [Documentation]    Opens the login page in a new browser.
    Open Browser    ${BASE_URL}/login    ${BROWSER}
    Set Window Size    1280    900
    Set Selenium Timeout    10 seconds
    Title Should Be    Log in | Barangay Certificate Request System

Login As
    [Documentation]    Logs in with a username and password from secrets.robot.
    [Arguments]    ${username}    ${password}
    Go To    ${BASE_URL}/login
    Wait Until Element Is Visible    id:username
    Input Text    id:username    ${username}
    Input Password    id:password    ${password}
    Click Button    id:login-button

Login As Resident
    Login As    ${RESIDENT}    ${RESIDENT_PASSWORD}
    Wait Until Page Contains Element    id:nav-new-request

Login As Secretary
    Login As    ${SECRETARY}    ${SECRETARY_PASSWORD}
    Wait Until Page Contains Element    id:nav-all-requests

Fill Request Form
    [Documentation]    Fills the new request form. Use EMPTY to leave a field blank.
    [Arguments]    ${document_type}    ${full_name}    ${purok}    ${purpose}    ${contact}
    Go To    ${BASE_URL}/resident/new
    Wait Until Element Is Visible    id:document_type
    Select From List By Value    id:document_type    ${document_type}
    Input Text    id:full_name    ${full_name}
    Input Text    id:purok    ${purok}
    Input Text    id:purpose    ${purpose}
    Input Text    id:contact_number    ${contact}
    Click Button    id:submit-request
    Wait Until Page Contains Element    css:#flash, #form-error

Invalid Input Should Show Error
    [Documentation]    Template keyword: submits a form with one bad field and checks the error beside it.
    [Arguments]    ${field}    ${bad_value}    ${expected_error}
    &{form}=    Create Dictionary    full_name=Juan Dela Cruz    purok=Purok 2
    ...    purpose=Employment requirement    contact_number=09171234567
    Set To Dictionary    ${form}    ${field}=${bad_value}
    Fill Request Form    Barangay Clearance    ${form}[full_name]    ${form}[purok]    ${form}[purpose]    ${form}[contact_number]
    Wait Until Element Is Visible    id:form-error
    Wait Until Element Contains    id:error-${field}    ${expected_error}
