import asyncio
from core.llm_service import LLMService
from core.token_optimizer import TokenOptimizer
from tracks.track_c.agent import TrackCOrchestrator

async def review_apex():
    llm = LLMService()
    optimizer = TokenOptimizer()
    
    apex_code = """
public without sharing class previewINVOICEvfPageController {
    public Order orderObj{get;set;} 
    public Invoices_Billing__c invoiceObj{get;set;}
    public String orderId {get;set;}
    public String tssLogoUrl {get;set;} 
    public String directPrintUrl {get;set;} 
    public List<OrderItem> OrderLineList{get;set;}
    // public List<OrderItem> labelsOrderLineList{get;set;}
    // public List<OrderItem> miscellaneousOrderLineList{get;set;}
    public String orderDate {get;set;}
    public Boolean term306010 {get;set;}
    public Boolean term30501010 {get;set;}
    public Boolean term30402010 {get;set;}
    public Boolean term3070 {get;set;}
    public Boolean term256015 {get;set;}
    public Boolean term207010 {get;set;}
    public Boolean term9010 {get;set;}
    public Boolean termCIA {get;set;}
    public Boolean termCOD {get;set;}
    public Boolean termNet30 {get;set;}
    public Boolean termNet45 {get;set;}
    public Boolean termNet60 {get;set;}
    public Boolean sparePartOpp {get;set;}
    public Boolean serviceContractOpp {get;set;}
    public Boolean machineOpp {get;set;}
    public Boolean labelsOpp {get;set;}
    public String POnumber {get;set;}
    public String invoiceName {get;set;}
    //public String selectedtemplate {get;set;}
    public Decimal invoiceProgressFactor {get;set;}
    public Integer invoiceProgressFactorValue {get;set;}
    public Integer invoiceProgressFactorNumber {get;set;}
    public Integer totalInv {get;set;}
    public Decimal actualDuties {get; set;}
    public Decimal actualFreight {get; set;}
    public Decimal actualInstallation {get; set;}
    public Decimal estimatedDuties {get; set;}
    public Decimal estimatedFreight {get; set;}
    public Decimal estimatedInstallation {get; set;}
    public Decimal grandTotal {get;set;}
    public String dueDate {get;set;}
    public String progressiveDueDate {get;set;}
    public String invoiceDate {get;set;}
    public Boolean isLastInv {get;set;}
    
    public String accPayableName {get;set;}
    public String testTerms {get;set;}
    
    public List<Payment_Term_Line__mdt> paymentTermLinesMtd {get;set;}

    

    public previewINVOICEvfPageController(){

        //current invoice
        String invoiceId = apexpages.currentpage().getparameters().get('id');
        invoiceProgressFactor = Decimal.ValueOf(apexpages.currentpage().getparameters().get('template'));
        invoiceProgressFactorNumber = Integer.ValueOf(apexpages.currentpage().getparameters().get('number'));
        totalInv = Integer.ValueOf(apexpages.currentpage().getparameters().get('total'));
        totalInv = totalInv - 1;
        system.debug('totalInv----'+ totalInv);
        system.debug('template selected Number----'+ invoiceProgressFactorNumber);
        system.debug('template selected value----'+ invoiceProgressFactor);
        isLastInv = false;
        if(invoiceProgressFactor != null && invoiceProgressFactor != 1 && invoiceProgressFactor != 100){
            invoiceProgressFactorValue = Integer.valueOf(invoiceProgressFactor * 100);
        }
        SObjectType invoiceType = Schema.getGlobalDescribe().get('Invoices_Billing__c');
        List<String> invoicefields = new List<String>(invoiceType.getDescribe().fields.getMap().keySet());
        String invquery =' SELECT ' +
                        String.join( invoicefields, ',' ) +
                        ' FROM Invoices_Billing__c WHERE  id = :invoiceId  LIMIT 1 ';
        invoiceObj = Database.query( invquery );
        
        System.debug('invoiceProgressFactor: '+invoiceProgressFactor);
        
        /*if(invoiceProgressFactor == 1)
        {
            Date d = Date.today();
            progressiveDueDate = DateTime.newInstance(d.year(),d.month(),d.day()).format('MM/dd/yyyy');
        }*/
        if(invoiceObj.Progressive_Due_Date__c != null){
            Date d = invoiceObj.Progressive_Due_Date__c;
            progressiveDueDate = DateTime.newInstance(d.year(),d.month(),d.day()).format('MM/dd/yyyy');
        }
        
        if(invoiceObj.createdDate != null){
            Date d = Date.valueOf(invoiceObj.createdDate);
            invoiceDate = DateTime.newInstance(d.year(),d.month(),d.day()).format('MM/dd/yyyy');
        }

        //current order
        orderId = invoiceObj.Confirmation_Order__c;
        invoiceName = invoiceObj.Name;
        SObjectType OrderType = Schema.getGlobalDescribe().get('Order');
        List<String> Orderfields = new List<String>(OrderType.getDescribe().fields.getMap().keySet());
        String query =' SELECT  Account.Name , SBQQ__Quote__r.Name,SBQQ__Quote__r.Machine_Serial_Number__c,Opportunity.RecordTypeId, Account.Accounts_Payable__r.Name, ' +
                        String.join( Orderfields, ',' ) +
                        ' FROM Order WHERE  id = :orderId  LIMIT 1 ';
        orderObj = Database.query( query );

        actualDuties = orderObj.Actual_Duties__c != null ? orderObj.Actual_Duties__c : 0.00;
        

        
        if (orderObj.EffectiveDate != null) {
            Date d = orderObj.EffectiveDate;
            orderDate = DateTime.newInstance(d.year(),d.month(),d.day()).format('MM/dd/yyyy');
        }
        system.debug('---orderDate---'+ orderDate);
        
        accPayableName = orderObj.Account.Accounts_Payable__r.Name ;

        //current order item list
        SObjectType OrderItemType = Schema.getGlobalDescribe().get('OrderItem');
        List<String> OrderItemfields = new List<String>(OrderItemType.getDescribe().fields.getMap().keySet());
        String query2 =' SELECT Product2.ProductCode, Product2.Name, Product2.Part_Number__c, Product2.Description, Product2.Image_URL__c, ' +String.join( OrderItemfields, ',' ) +' FROM OrderItem WHERE OrderId =: orderId  ORDER BY OrderItemNumber '; //
        OrderLineList = Database.query( query2 );

        // for(OrderItem oi : OrderLineList) {
        //     if(oi.Product2.Family == 'Labels'){
        //         labelsOrderLineList.add(oi); 
        //     }else if(oi.Product2.Family == 'Miscellaneous'){
        //         miscellaneousOrderLineList.add(oi);
        //     }
        // }
        
        testTerms='Thirty percent (30%) Deposit: Due with the signed Order Confirmation. (NOTE: Order will not go into production schedule until deposit is received) Sixty percent (60%) Payment: Due upon completion of construction at manufacturers facility. Ten percent (10%) Final Payment: 30 Days after machines arrival at customers facility or upon machine installation completion. Whichever arrives first.';

        //get tss logo from document
        document logoDocument =[SELECT name FROM document WHERE Name ='LOGO' WITH SECURITY_ENFORCED LIMIT 1];
        tssLogoUrl = URL.getSalesforceBaseUrl().toExternalForm() + '/servlet/servlet.ImageServer?id=' + logoDocument.Id + '&oid=' + UserInfo.getOrganizationId();
        system.debug('--tssLogoUrl---'+tssLogoUrl);


        document doc = [SELECT Id FROM Document WHERE DeveloperName='Direct_Print_LOGO' LIMIT 1];
        String baseUrl = URL.getOrgDomainUrl().toExternalForm();
        directPrintUrl = baseUrl + '/servlet/servlet.ImageServer?id=' + doc.Id + '&oid=' + UserInfo.getOrganizationId();
        //define invoice progress factor
        // if(selectedtemplate == '0'){
        //     invoiceProgressFactor = 1;
        // }
        // system.debug('invoiceProgressFactor---'+invoiceProgressFactor);

        if(invoiceProgressFactorNumber == 1){
            Date d = Date.today();
            progressiveDueDate = DateTime.newInstance(d.year(),d.month(),d.day()).format('MM/dd/yyyy');
        }
        
        
        if(invoiceProgressFactorNumber == totalInv){
            isLastInv = true;
        }
        System.debug('invoiceProgressFactorNumber:'+invoiceProgressFactorNumber);
        System.debug('isLastInv:'+isLastInv);
        
        Payment_Terms__mdt paymentTermsMtd = [SELECT Id, MasterLabel, DeveloperName FROM Payment_Terms__mdt WHERE MasterLabel =:orderObj.SBQQ__PaymentTerm__c];
        paymentTermLinesMtd = new List<Payment_Term_Line__mdt> ();
        paymentTermLinesMtd = [SELECT MasterLabel, heading__c, content__c, order__c  FROM Payment_Term_Line__mdt WHERE Payment_Terms_mtd__c =:paymentTermsMtd.id WITH SECURITY_ENFORCED ORDER BY order__c];

        
        if(orderObj.SBQQ__PaymentTerm__c == '30/60/10' || invoiceObj.Terms__c == '30/60/10'){
            term306010 = true;
            
            system.debug('33--term306010---'+term306010);
        }else if(orderObj.SBQQ__PaymentTerm__c == '30/50/10/10' || invoiceObj.Terms__c == '30/50/10/10'){
            term30501010 = true;
        }else if(orderObj.SBQQ__PaymentTerm__c == '30/40/20/10' || invoiceObj.Terms__c == '30/40/20/10'){
            term30402010 = true;
        }else if(orderObj.SBQQ__PaymentTerm__c == '30/70' || invoiceObj.Terms__c == '30/70'){
            term3070 = true;
        }else if(orderObj.SBQQ__PaymentTerm__c == '25/60/15' || invoiceObj.Terms__c == '25/60/15'){
            term256015 = true;
        }else if(orderObj.SBQQ__PaymentTerm__c == '20/70/10' || invoiceObj.Terms__c == '20/70/10'){
            term207010 = true;
        }else if(orderObj.SBQQ__PaymentTerm__c == '90/10' || invoiceObj.Terms__c == '90/10'){
            term9010 = true;
        }else if(orderObj.SBQQ__PaymentTerm__c == 'CIA' || invoiceObj.Terms__c == 'CIA'){
            termCIA = true;
            Date tempD = Date.valueOf(invoiceObj.createdDate);
            dueDate = DateTime.newInstance(tempD.year(),tempD.month(),tempD.day()).format('MM/dd/yyyy');
        }else if(orderObj.SBQQ__PaymentTerm__c == 'COD' || invoiceObj.Terms__c == 'COD'){
            termCOD = true;
            Date tempD = Date.valueOf(invoiceObj.createdDate);
            dueDate = DateTime.newInstance(tempD.year(),tempD.month(),tempD.day()).format('MM/dd/yyyy');
        }else if((orderObj.SBQQ__PaymentTerm__c == 'Net 30' || invoiceObj.Terms__c == 'Net 30') || (orderObj.SBQQ__PaymentTerm__c == 'Net - 30' || invoiceObj.Terms__c == 'Net - 30')){
            termNet30 = true;
            Date tempD = Date.valueOf(invoiceObj.createdDate).addDays(30);
            dueDate = DateTime.newInstance(tempD.year(),tempD.month(),tempD.day()).format('MM/dd/yyyy');
        }else if((orderObj.SBQQ__PaymentTerm__c == 'Net 45' || invoiceObj.Terms__c == 'Net 45') || (orderObj.SBQQ__PaymentTerm__c == 'Net - 45' || invoiceObj.Terms__c == 'Net - 45')){
            termNet45 = true;
            Date tempD = Date.valueOf(invoiceObj.createdDate).addDays(45);
            dueDate = DateTime.newInstance(tempD.year(),tempD.month(),tempD.day()).format('MM/dd/yyyy');
        }else if((orderObj.SBQQ__PaymentTerm__c == 'Net 60' || invoiceObj.Terms__c == 'Net 60') || (orderObj.SBQQ__PaymentTerm__c == 'Net - 60' || invoiceObj.Terms__c == 'Net - 60')){
            termNet60 = true;
            Date tempD = Date.valueOf(invoiceObj.createdDate).addDays(60);
            dueDate = DateTime.newInstance(tempD.year(),tempD.month(),tempD.day()).format('MM/dd/yyyy');
        }else if( (orderObj.SBQQ__PaymentTerm__c == 'Net 10' || invoiceObj.Terms__c == 'Net 10') || (orderObj.SBQQ__PaymentTerm__c == 'Net - 10' || invoiceObj.Terms__c == 'Net - 10')){
            Date tempD = Date.valueOf(invoiceObj.createdDate).addDays(10);
            dueDate = DateTime.newInstance(tempD.year(),tempD.month(),tempD.day()).format('MM/dd/yyyy');
        }else if((orderObj.SBQQ__PaymentTerm__c == 'Due Upon Receipt' || invoiceObj.Terms__c == 'Due Upon Receipt') && invoiceObj.Due_Date__c != null ){
            
            Date d = invoiceObj.Due_Date__c;
            dueDate = DateTime.newInstance(d.year(),d.month(),d.day()).format('MM/dd/yyyy');
        }
        system.debug('11--term306010---'+term306010);
        if(orderObj.Opportunity.RecordTypeId == Constants.MachineOpportunityRecordTypeId){
            POnumber = 'MO-'+orderObj.OrderNumber;
            machineOpp = true;
            system.debug('22--term306010---'+term306010);
        }else if(orderObj.Opportunity.RecordTypeId == Constants.sparePartOpportunityRecordTypeId){
            POnumber = 'SP-'+orderObj.OrderNumber;
            sparePartOpp = true;
            system.debug('44--term306010---'+term306010);
        }else if(orderObj != null && orderObj.Opportunity.RecordTypeId == Constants.serviceContractOpportunityRecordTypeId){
            serviceContractOpp = true;
        }else if (orderObj != null && orderObj.Opportunity.RecordTypeId == Schema.SObjectType.Opportunity.getRecordTypeInfosByDeveloperName().get('DP_Labels').getRecordTypeId()) {
            labelsOpp = true;
        }   
        system.debug('55--term306010---'+term306010); 
        grandTotal=0;
        if(orderObj.Tax_Amount__c != null && invoiceProgressFactor != null  && invoiceProgressFactor != 100 && serviceContractOpp!=true){
            grandTotal+=orderObj.Tax_Amount__c * invoiceProgressFactor;
        }

        if(orderObj.Actual_Installation_Cost__c != null && invoiceProgressFactor != null && invoiceProgressFactor != 100 && serviceContractOpp!=true){
            grandTotal+=orderObj.Actual_Installation_Cost__c * invoiceProgressFactor;
        }

        if((isLastInv || invoiceProgressFactorNumber == 0) && orderObj.Actual_Duties__c != null && serviceContractOpp!=true){
            grandTotal+=orderObj.Actual_Duties__c ;
        }

        if((isLastInv || invoiceProgressFactorNumber == 0)  && orderObj.Actual_Freight_Cost__c != null  && serviceContractOpp!=true){
            grandTotal+=orderObj.Actual_Freight_Cost__c;
        }

        if(orderObj.TotalAmount != null && invoiceProgressFactor != null && invoiceProgressFactor != 100){
            grandTotal+=orderObj.TotalAmount * invoiceProgressFactor;
        }

    }
    
@AuraEnabled
public static String savePDFOrder(String recordId,String selectedTemplate,String selectedTemplateNumber, String total, String selectedTemplateDisplayName){
    try {
        // Add input validation
        if(String.isBlank(recordId)) {
            throw new AuraHandledException('Record ID is required');
        }
        if(String.isBlank(selectedTemplate)) {
            throw new AuraHandledException('Template selection is required');
        }
        
        System.debug('savePDFOrder called with recordId: ' + recordId + ', selectedTemplate: ' + selectedTemplate);
        System.debug('selectedTemplateDisplayName: ' + selectedTemplateDisplayName);
        
        PageReference pdfPage = new PageReference('/apex/previewINVOICEvfPage');
        pdfPage.getParameters().put('Id', recordId);
        pdfPage.getparameters().put('template',selectedTemplate);
        pdfPage.getParameters().put('number', selectedTemplateNumber);
        pdfPage.getParameters().put('total', total);

        system.debug('PDF page parameters set');
        
        Blob pdfContent;                                
        if(Test.isRunningTest()) { 
            pdfContent = Blob.valueOf('UNIT.TEST');
        } else {
            try {
                pdfContent = pdfPage.getContent();
                system.debug('PDF content generated successfully');
            } catch(Exception pdfException) {
                System.debug('Error generating PDF: ' + pdfException.getMessage());
                throw new AuraHandledException('Error generating PDF: ' + pdfException.getMessage());
            }
        }
        
        // Query invoice with error handling
        List<Invoices_Billing__c> invoiceList = [SELECT Id, Name,
                                                        Confirmation_Order__c, Invoice_Document_Id__c,
                                                        Confirmation_Order__r.Account.Name
                                                FROM Invoices_Billing__c
                                                WHERE id = :recordId 
                                                WITH SECURITY_ENFORCED 
                                                LIMIT 1];
        
        if(invoiceList.isEmpty()) {
            throw new AuraHandledException('Invoice record not found');
        }
        
        Invoices_Billing__c invoiceObj = invoiceList[0];
        
        if(invoiceObj.Confirmation_Order__r?.Account?.Name == null) {
            throw new AuraHandledException('Invoice must have a related Order with Account information');
        }
        
        // Create attachment
        Attachment attach1 = new Attachment();
        attach1.ParentId = recordId;
        // Clean the display name for filename safety
        String cleanDisplayName = selectedTemplateDisplayName.replace('/', '-')
                                                   .replace('\\\\', '-')
                                                   .replace(':', '-')
                                                   .replace('*', '-')
                                                   .replace('?', '-')
                                                   .replace('"', '-')
                                                   .replace('<', '-')
                                                   .replace('>', '-')
                                                   .replace('|', '-');
        attach1.Name = 'INVOICE-' + invoiceObj.Name + ' - ' + cleanDisplayName + ' - ' + invoiceObj.Confirmation_Order__r.Account.Name + ' -' + system.now();
        attach1.Body = pdfContent;
        attach1.contentType = 'application/pdf';
        
        try {
            insert attach1;
            system.debug('Attachment created successfully: ' + attach1.Id);
        } catch(DmlException attachException) {
            System.debug('Error creating attachment: ' + attachException.getMessage());
            throw new AuraHandledException('Error creating attachment: ' + attachException.getMessage());
        }

        // Create document
        Document doc = new Document();
        doc.Name = 'INVOICE-' + invoiceObj.Name + ' - ' + cleanDisplayName + ' - ' + invoiceObj.Confirmation_Order__r.Account.Name + system.now() + '.PDF'; 
        doc.Description = invoiceObj.Confirmation_Order__r.Account.Name;
        doc.Body = pdfContent;
        
        // Get folder with error handling
        String folderName = System.Label.Order_Document_Folder;
        List<Folder> folderList = [SELECT id, DeveloperName FROM Folder WHERE Name = :folderName LIMIT 1];
        
        if(folderList.isEmpty()) {
            throw new AuraHandledException('Document folder not found: ' + folderName);
        }
        
        doc.FolderId = folderList[0].id;
        
        try {
            Database.SaveResult insertResult = Database.Insert(doc, true);
            system.debug('Document created successfully: ' + doc.Id);
            system.debug('Document insert result: ' + insertResult);
            
            // Update invoice record
            invoiceObj.Invoice_Document_Id__c = doc.Id;
            update invoiceObj;
            
            return doc.Id;
        } catch(DmlException docException) {
            System.debug('Error creating document: ' + docException.getMessage());
            throw new AuraHandledException('Error creating document: ' + docException.getMessage());
        }
        
    } catch(AuraHandledException ahe) {
        // Re-throw AuraHandledException as-is
        throw ahe;
    } catch(Exception e) {
        System.debug('Unexpected error in savePDFOrder: ' + e.getMessage());
        System.debug('Stack trace: ' + e.getStackTraceString());
        throw new AuraHandledException('Unexpected error: ' + e.getMessage());
    }
}

    @AuraEnabled
    public static Order getOrderObject(String invoiceId){
        try {
            //current invoice
            SObjectType invoiceType = Schema.getGlobalDescribe().get('Invoices_Billing__c');
            List<String> invoicefields = new List<String>(invoiceType.getDescribe().fields.getMap().keySet());
            String invquery =' SELECT  ' +
                            String.join( invoicefields, ',' ) +
                            ' FROM Invoices_Billing__c WHERE  id = :invoiceId  LIMIT 1 ';
            Invoices_Billing__c invoiceObj = Database.query( invquery );

            //current order
            
            system.debug('--invoiceObj.Confirmation_Order__c--'+invoiceObj.Confirmation_Order__c);
            if (invoiceObj.Confirmation_Order__c != null) {
                String orderId = invoiceObj.Confirmation_Order__c;
                SObjectType OrderType = Schema.getGlobalDescribe().get('Order');
                List<String> Orderfields = new List<String>(OrderType.getDescribe().fields.getMap().keySet());
                String query =' SELECT Account.Name , SBQQ__Quote__r.SBQQ__PrimaryContact__c , Opportunity.RecordType.DeveloperName, ' +
                                String.join( Orderfields, ',' ) +
                                ' FROM Order WHERE  id = :orderId  LIMIT 1 ';
                system.debug('--return orderObj--'+Database.query( query ));
                return Database.query( query );    
            }else{
                system.debug('--return --');
                return null;
            }
        } catch (Exception e) {
            throw new AuraHandledException(e.getMessage());
        }
    }
}
"""

    orchestrator = TrackCOrchestrator(llm, optimizer)
    print(f"=== REVIEWING APEX CODE: AUTOMATED QA ===\n")
    
    result = await orchestrator.run(apex_code)
    
    print("\n--- RESULTS ---\n")
    print(f"ANALYSIS:\n{result['analysis']}\n")
    print(f"BUGS & SMELLS FOUND:\n{result['bugs']}\n")
    print(f"FIXED/REFACTORED CODE:\n{result['fixes']}\n")
    print(f"UNIT TEST SUGGESTIONS:\n{result['tests']}\n")

if __name__ == "__main__":
    asyncio.run(review_apex())
