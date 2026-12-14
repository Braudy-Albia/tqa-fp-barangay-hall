*** Settings ***
Documentation     Automated UI tests (M5). Start the app and run "python seed.py" first,
...               then from the repository root run:  robot -d evidence/robot tests/robot
Resource          resource.robot
Suite Setup       Open App
Suite Teardown    Close All Browsers
Test Setup        Go To    ${BASE_URL}/logout

*** Test Cases ***
RF-01 Resident Can Log In
    [Documentation]    FR-01. A resident with a valid password lands on My Requests.
    [Tags]    smoke    login
    Login As Resident
    Page Should Contain Element    id:my-requests
    Page Should Contain    Liza Mae Dumaguit (Resident)

RF-02 Secretary Can Log In
    [Documentation]    FR-01. The secretary lands on All Requests.
    [Tags]    smoke    login
    Login As Secretary
    Page Should Contain Element    id:all-requests

RF-03 Wrong Password Is Rejected
    [Documentation]    FR-01 negative. A wrong password shows an error and no session starts.
    [Tags]    login    negative
    Login As    ${RESIDENT}    wrong-password-123
    Wait Until Element Contains    id:login-error    Invalid username or password.

RF-04 Resident Cannot Open Secretary Page
    [Documentation]    FR-02 negative. A resident who opens /secretary gets error 403.
    [Tags]    security    negative
    Login As Resident
    Go To    ${BASE_URL}/secretary
    Wait Until Element Contains    id:error-title    Error 403

RF-05 Resident Submits A Clearance Request
    [Documentation]    FR-03, FR-04, FR-05. A valid request is saved with a reference number and PHP 100 fee.
    [Tags]    smoke    request
    Login As Resident
    Fill Request Form    Barangay Clearance    Juan Dela Cruz    Purok 2    Employment requirement    09171234567
    Wait Until Element Contains    id:flash    Your reference number is BRGY-
    Element Should Contain    id:flash    Fee: PHP 100

RF-06 Indigency Request Is Free
    [Documentation]    FR-04 boundary. The Certificate of Indigency fee is PHP 0.
    [Tags]    request
    Login As Resident
    Fill Request Form    Certificate of Indigency    Juan Dela Cruz    Purok 2    Medical assistance    09171234567
    Wait Until Element Contains    id:flash    Fee: PHP 0

RF-07 Request Form Rejects Invalid Input
    [Documentation]    FR-03 negative and boundary. Data driven: each row has one bad field.
    [Tags]    request    negative
    [Setup]    Run Keywords    Go To    ${BASE_URL}/logout    AND    Login As Resident
    [Template]    Invalid Input Should Show Error
    purpose      Help                 Purpose must be 5 to 200 characters.
    contact_number    0917123456           Contact number must be 11 digits starting with 09.
    contact_number    08171234567          Contact number must be 11 digits starting with 09.
    full_name    J                    Full name must be 2 to 100 characters.
    purok        ${EMPTY}             Purok is required.

RF-08 Secretary Searches By Reference Number
    [Documentation]    FR-08. Searching an exact reference shows only that request.
    [Tags]    search
    Login As Secretary
    Go To    ${BASE_URL}/secretary?q=
    Wait Until Element Is Visible    id:q
    Input Text    id:q    BRGY-2026-0002
    Click Button    id:search-button
    Wait Until Element Contains    id:result-count    1 request(s) found
    Page Should Contain Element    id:row-BRGY-2026-0002

RF-09 Search With No Match Shows Message
    [Documentation]    FR-08 negative. An unknown reference shows "No request found".
    [Tags]    search    negative
    Login As Secretary
    Go To    ${BASE_URL}/secretary?q=
    Wait Until Element Is Visible    id:q
    Input Text    id:q    BRGY-2026-9999
    Click Button    id:search-button
    Wait Until Element Contains    id:no-results    No request found.

RF-10 Secretary Filters By Status
    [Documentation]    FR-07. Filtering by Released shows only Released requests.
    [Tags]    search
    Login As Secretary
    Go To    ${BASE_URL}/secretary?q=
    Wait Until Element Is Visible    id:status
    Select From List By Value    id:status    Released
    Click Button    id:search-button
    Wait Until Location Contains    status=Released
    Page Should Not Contain Element    css:#all-requests .status-pending
    Page Should Contain Element    css:#all-requests .status-released

RF-11 Secretary Moves Request To Next Status
    [Documentation]    FR-09. A Pending request moves to Processing.
    [Tags]    status
    Login As Secretary
    Wait Until Element Is Visible    id:advance-BRGY-2026-0003
    Click Button    id:advance-BRGY-2026-0003
    Wait Until Element Contains    id:flash    BRGY-2026-0003 is now Processing.
