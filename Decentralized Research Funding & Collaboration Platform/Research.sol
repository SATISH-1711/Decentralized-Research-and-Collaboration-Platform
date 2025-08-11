pragma solidity >= 0.8.11 <= 0.8.11;
pragma experimental ABIEncoderV2;
//Research solidity code
contract Research {

    uint public userCount = 0; 
    mapping(uint => user) public userList; 
     struct user
     {
       string username;
       string password;
       string phone;
       string email;
       string user_type;
     }

     function updateMessaging(uint i, string memory value) public { 
      userList[i].phone = value;
   }
 
   // events 
   event userCreated(uint indexed _userId);
   
   //function  to save user details to Blockchain
   function saveUser(string memory uname, string memory pass, string memory phone, string memory email, string memory ut) public {
      userList[userCount] = user(uname, pass, phone, email, ut);
      emit userCreated(userCount);
      userCount++;
    }

     //get user count
    function getUserCount()  public view returns (uint) {
          return  userCount;
    }

    uint public profileCount = 0; 
    mapping(uint => profile) public profileList; 
     struct profile
     {
       string profilename;
       string research_id;
       string research_work;
       string description;
       string technologies;
       string expertise;
       string required_funds;   
       string funding_status;
       string upload_date;       
     }
 
   // events 
   event profileCreated(uint indexed _profileId);
   
   //function  to save profile details to Blockchain
   function saveResearch(string memory pname, string memory rid, string memory rwork, string memory desc, string memory tech, string memory exp, string memory rf, string memory fs, string memory udate) public {
      profileList[profileCount] = profile(pname, rid, rwork, desc, tech, exp, rf, fs, udate);
      emit profileCreated(profileCount);
      profileCount++;
    }

    function updateProgress(uint i, string memory value) public { 
      profileList[i].upload_date = value;
   }

    function updateFunding(uint i, string memory value) public { 
      profileList[i].funding_status = value;
   }
  
   //get profile count
    function getProfileCount()  public view returns (uint) {
          return  profileCount;
    }
   
    function getUsername(uint i) public view returns (string memory) {
        user memory doc = userList[i];
	return doc.username;
    }

    function getPassword(uint i) public view returns (string memory) {
        user memory doc = userList[i];
	return doc.password;
    }

    function getPhone(uint i) public view returns (string memory) {
        user memory doc = userList[i];
	return doc.phone;
    }    

    function getEmail(uint i) public view returns (string memory) {
        user memory doc = userList[i];
	return doc.email;
    }

    function getUserType(uint i) public view returns (string memory) {
        user memory doc = userList[i];
	return doc.user_type;
    }      

    function getProfileName(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.profilename;
    }

    function getResearchId(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.research_id;
    }

    function getResearchWork(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.research_work;
    }

    function getDescription(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.description;
    }

    function getTechnologies(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.technologies;
    }
    
    function getExpertise(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.expertise;
    }
    function getRequiredFunds(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.required_funds;
    }

    function getFundingStatus(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.funding_status;
    }

    function getUploadDate(uint i) public view returns (string memory) {
        profile memory doc = profileList[i];
	return doc.upload_date;
    }
        
}