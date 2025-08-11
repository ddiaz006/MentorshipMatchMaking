import os,sys
import csv
import random

debug = False

## next year: get all academic positions, get all institutes, US-but-lots-of-CERN

# CSV from spread
responses = open('Example.csv')
#responses = open('uscms_2023.csv')
people = {}

csv_reader = csv.DictReader(responses,delimiter=',')

# Print the header keys (field names)
header_keys = csv_reader.fieldnames
print("Header Keys:", header_keys)

line_count = 0
header_length = len(header_keys)

for line in csv_reader:
    if line_count >= 0:
        line['index'] = line_count
        people[str(line_count)] = line
    line_count += 1
    # Check if the number of fields in the line matches the number of header fields
    if len(line) != header_length+1:
        print(f"Mismatch in number of fields for line {line_count}:")
        print(f"Line has {len(line)} fields; expected {header_length} fields.")
        print("Line content:", line)
        # Check if 'Name' is a valid key before printing
        if 'Name' in line:
            print("Name value:", line['Name'])
        else:
            print("'Name' key not found in this line.")

    #print(line["Cell"])  #-- works in the 2023 file 
    print(line_count,'.  ',line["Name"], '  --',line["Role"])
print("read",line_count,"responses")

responses.close()


########## Stolen from ChatGPT to search for duplicate entries
# Initialize dictionaries to track occurrences by role
names_by_role = {'Mentor': {}, 'Mentee': {}}
emails_by_role = {'Mentor': {}, 'Mentee': {}}

# List to track keys to be removed and store duplicate details
keys_to_remove = []
duplicates = []
# Iterate over the people dictionary to find duplicates
for key, person in people.items():
    role = person['Role']
    name = person['Name']
    email = person['Email']

    # Update name occurrences for this role
    if name in names_by_role[role]:
        names_by_role[role][name].append(key)
        # Only append key if not already marked for removal
        if key not in keys_to_remove:
            keys_to_remove.append(key)
            duplicates.append(person)  # Store duplicate info
    else:
        names_by_role[role][name] = [key]

    # Update email occurrences for this role
    if email in emails_by_role[role]:
        emails_by_role[role][email].append(key)
        # Only append key if not already marked for removal
        if key not in keys_to_remove:
            keys_to_remove.append(key)
            duplicates.append(person)  # Store duplicate info
    else:
        emails_by_role[role][email] = [key]

# Remove duplicates from the people dictionary
for key in keys_to_remove:
    del people[key]

# Print duplicates if found
if duplicates:
    print("****************************** Duplicates ***********************************************")
    print("Duplicates found based on name or email with the same role:")
    for duplicate in duplicates:
        print(f"Name: {duplicate['Name']}, Email: {duplicate['Email']}, Role: {duplicate['Role']}")
else:
    print("****************************** Duplicates ***********************************************")
    print("No duplicates found based on your criteria.")

print("************************** End Duplicates ***********************************************")
#########



for pid, details in people.items():
    details["MatchName"] = 'none'
    #requested by Chiara and Corrinne
    if details['Name'] == 'Chiara': details["MatchName"] = "corrinne mills"
    if details['Name'] == "corrinne mills": details["MatchName"] = 'Chiara'
    #requested by Dylan and Zachary
    if details['Name'] == 'Dylan Blend': details["MatchName"] = "Zachary Flowers"
    if details['Name'] == "Zachary Flowers": details["MatchName"] = 'Dylan Blend'
    #requested by Dylan and Zachary
    if details['Name'] == 'Jesse Olsson': details["MatchName"] = "Stephen Mrenna"
    if details['Name'] == "Stephen Mrenna": details["MatchName"] = 'Jesse Olsson'
    #Roya wants senior and Fermilab based
    if details['Name'] == 'Lothar Bauerdick': details["MatchName"] = "Roy Cruz"
    if details['Name'] == "Roy Cruz": details["MatchName"] = 'Lothar Bauerdick'

# could come get keys and randomly shuffle them...
print(people.keys())
keys = list(people.keys())
random.shuffle(keys)
#print(keys)
count_mentee=0
count_mentor=0
paired=0
f=open('pairings.csv', 'w')
print('Mentor,MentorEmail,Mentee,MenteeEmail',file=f) 
#for pid,menteeinfo in people.items():
for key in keys:
    menteeinfo = people[key]
    if menteeinfo['Role'] == 'Mentor': 
      count_mentor+=1
      continue  #loop only over mentees
    count_mentee+=1
    print('------------------------ Processing',menteeinfo['Name'],'---------------------------')
    #for pid2,mentorinfo in people.items():
    for key2 in keys:
        mentorinfo = people[key2]
        if menteeinfo['MatchName'] != 'none': continue #already matched
        if mentorinfo['MatchName'] != 'none': continue #already matched
        if mentorinfo['Role'] == 'Mentee': continue #loop only over mentors
        if mentorinfo['Name'] == menteeinfo['Name']: continue #some sign up as both
        #print('Possible mentor:',mentorinfo['Name'])

        # institute
        #if menteeinfo['Institute'] == mentorinfo['Institute']: 
        #    if debug: print('failing due to same institute')
        #    continue
            
        # senior vs junior mentor wanted
        if ('student' in menteeinfo['PositionWanted']) and not ('Postdoc' in mentorinfo['Position'] or 'student' in mentorinfo['Position']):
            if debug: print('failing: request very JR mentor')
            continue
        if ('Postdoc' in menteeinfo['PositionWanted'] and 'Faculty' not in menteeinfo['PositionWanted']) and not ('Postdoc' in mentorinfo['Position']):
            if debug: print('failing: request PD not faculty')
            continue
        if menteeinfo['PositionWanted'] == 'Faculty member' and 'Faculty' not in mentorinfo['Position']: 
            if debug: print('Failing: request SR mentor')
            continue

        # types of mentoring
        if 'Allyship' in menteeinfo['TypeWanted'] and 'Allyship' not in mentorinfo['Provide']:
            if debug: print('failing due to Allyship not offered')
            continue
        if 'Allyship' in mentorinfo['Provide'] and not 'Allyship' in menteeinfo['TypeWanted']:
            if debug: print('failing due to Allyship offered but not wanted')
            continue
        if ('applications' in menteeinfo['TypeWanted'] or 'CV' in menteeinfo['TypeWanted']) and not ('applications' in mentorinfo['Provide'] or 'CV' in mentorinfo['Provide']):
            if debug: print('failing due to applications/CV not offered')
            continue
        if 'growth' in menteeinfo['TypeWanted'] and 'growth' not in mentorinfo['Provide']:
            if debug: print('failing due to growth not offered')
            continue

        # region
        if ('US' in menteeinfo['Region'] or 'Fermilab' in menteeinfo['Region']) and not ('US' in mentorinfo['Region'] or 'Fermilab' in mentorinfo['Region']):
            if debug: print('failing due to mentor not US/FNAL')
            continue
        if 'CERN' in menteeinfo['Region'] and not ('CERN' in mentorinfo['Region'] or 'CERN' in mentorinfo['Requests']):
            if debug: print('failing due to mentor not CERN')
            continue

        
        print('PAIRED: mentee = ',menteeinfo['Name'],' mentor = ',mentorinfo['Name'])
        print('Mentee Contacts = ',menteeinfo['Email'],menteeinfo['index'])
        print('Mentor Contacts = ',mentorinfo['Email'],mentorinfo['index'])
        print('Mentee request:',menteeinfo['Requests'])
        print('Mentor request:',mentorinfo['Requests'])
        menteeinfo['MatchName'] = mentorinfo['Name']
        mentorinfo['MatchName'] = menteeinfo['Name']
        print( mentorinfo['Name'], ',',mentorinfo['Email'],',', menteeinfo['Name'],',',menteeinfo['Email'],file=f) 
        paired+=1
    

## Pass #2 with less strict criteria
#for pid,menteeinfo in people.items():
for key in keys:
    menteeinfo = people[key]
    if menteeinfo['MatchName'] != 'none': continue #already matched
    if menteeinfo['Role'] == 'Mentor': continue  #loop only over mentees
    print('------------------------ Processing again',menteeinfo['Name'],'---------------------------')
    #print menteeinfo
    #for pid2,mentorinfo in people.items():
    for key2 in keys:
        mentorinfo = people[key2]
        if menteeinfo['MatchName'] != 'none': continue #already matched
        if mentorinfo['MatchName'] != 'none': continue #already matched
        if mentorinfo['Role'] == 'Mentee': continue #loop only over mentors
        if mentorinfo['Name'] == menteeinfo['Name']: continue #some sign up as both

        #print 'Possible mentor:',mentorinfo['Name']

        # institute
        #if menteeinfo['Institute'] == mentorinfo['Institute']: 
        #    if debug: print('failing due to same institute')
        #    continue

        # senior vs junior mentor wanted
        if menteeinfo['PositionWanted'] == 'Faculty member' and 'Faculty' not in mentorinfo['Position']: 
            if debug: print('Failing: request SR mentor')
            continue

        # types of mentoring
        if 'Allyship' in menteeinfo['TypeWanted'] and 'Allyship' not in mentorinfo['TypeWanted']:
            if debug: print('failing due to Allyship not offered')
            continue

        # region
        
        print('PAIRED: mentee = ',menteeinfo['Name'],' mentor = ',mentorinfo['Name'])
        print('Mentee Contacts = ',menteeinfo['Email'],menteeinfo['index'])
        print('Mentor Contacts = ',mentorinfo['Email'],mentorinfo['index'])
        print('Mentee request:',menteeinfo['Requests'])
        print('Mentor request:',mentorinfo['Requests'])
        menteeinfo['MatchName'] = mentorinfo['Name']
        mentorinfo['MatchName'] = menteeinfo['Name']
        print( mentorinfo['Name'], ',',mentorinfo['Email'],',', menteeinfo['Name'],',',menteeinfo['Email'],file=f) 
        paired+=1
    


print ('------------------------------------')
print ('------------------------------------')
for pid,menteeinfo in people.items():
    if menteeinfo['Role'] != 'Mentee': continue
    if menteeinfo['MatchName'] == 'none': 
        print ('MENTEE NOT PAIRED. Details:',menteeinfo)
        print( 'None,None,', menteeinfo['Name'],',',menteeinfo['Email'],file=f)

print ('------------------------------------')
for pid,mentorinfo in people.items():
    if mentorinfo['Role'] != 'Mentor': continue
    if mentorinfo['MatchName'] == 'none': 
        print ('MENTOR AVAILABLE. Details:',mentorinfo)

print('--------------------------------------------------------')
print('Number of mentees: ', count_mentee)
print('Number of mentors: ', count_mentor)
print('Number of matches: ', paired)
#CSV results mentors
f2=open('Pairings.txt', 'w') 
for key in keys:
    mentorPaired = people[key]
    if mentorPaired['Role'] == 'Mentor':
      print( 'Pairing: ',mentorPaired['Name'],' --- ', mentorPaired['MatchName'],file=f2) 
f.close()
f2.close()
# at the end:
# check special requests
