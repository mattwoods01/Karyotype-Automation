Tool to automate karyotype characterization analysis

<u>**Format Requirements:**</u>

1. **1.** Must be either a .txt file with the specified headers and format or zip file containting .txt 
2. **2.** Reference file, if being used, must also be the same exact format as the other .txt files as well

<u>**Headers:**</u>

Files uploaded need to at least contain:

1. **1.** Probeset ID
2. **2.** Characterization headers:
    1. Can be anything, but will usually be KS-XXXXX_X_XXX-XXXXX.rhchp
3. **3.** If using reference file or zip file containing multiple files, at least one Probeset ID must match across all used files

<u>**Additional information:**</u>

1. **1.** .txt files can be filtered or unfiltered of NoCalls.  If using filtered, it is not guranteed that all files used in a single project will each contain the exact same probeset IDs
2. **2.** Files are filtered of NoCalls and merged by Probeset ID column by column, meaning, each pair of columns is merged together by matching Probeset ID while retaining all ID's, matched or unmatched.  
    1. A filter mask is applied to the pair of columns in order to find and remove any NoCall strings found.  NaN values are also removed from the data and will remove the entire row even if the other column has a hit.  This is to ensure the whole row is not deleted for all columns if a NoCall is found for one sample
3. **3.** Correlations are calculated column by column after merge and filter
4. **4.** If more than one header is detected in reference file then warning will be given to user that tool cannot continue.  Simply refresh the page or upload a new reference file to overwrite the previous one and continue with workflow.

<u>**Available Combination of Uploaded Files:**</u>

1. **1.** One text file
2. **2.** One zip file containing text files only
3. **3.** One text file and one reference file
4. **4.** One zip file containing text files only and one reference file
