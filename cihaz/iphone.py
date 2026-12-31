"""iPhone icin hazir Kestirme dosyasi (imzasiz). macOS'ta 'shortcuts sign' ile imzalanir."""
import plistlib,sys
A='https://script.google.com/macros/s/AKfycbyiiJOo6ZJDfAXb45pddrzmYA3g0PpN3FSL-J15sDXfd9A_yV-6NuEMuSIiYq-I3RUtGQ/exec'; B='https://tkmservices.ibb.gov.tr/web/api/TrafficData/v4/SegmentData'
ek=lambda u,ad:{'Value':{'OutputName':ad,'OutputUUID':u,'Type':'ActionOutput'},'WFSerializationType':'WFTextTokenAttachment'}
is_=lambda i,**p:{'WFWorkflowActionIdentifier':'is.workflow.actions.'+i,'WFWorkflowActionParameters':p}
U=['A1B2C3D4-0000-4000-8000-00000000000%d'%i for i in range(5)]
akis=[is_('downloadurl',WFURL=A+'?f=trafiksor&c=yedek',WFHTTPMethod='GET',UUID=U[0]),
 is_('detect.text',WFInput=ek(U[0],'Contents of URL'),UUID=U[1]),
 is_('conditional',GroupingIdentifier=U[4],WFControlFlowMode=0,WFCondition=99,WFConditionalActionString='BOS',WFInput={'Type':'Variable','Variable':ek(U[1],'Text')}),
 is_('downloadurl',WFURL=B,WFHTTPMethod='GET',UUID=U[2]),
 is_('downloadurl',WFURL=A,WFHTTPMethod='POST',ShowHeaders=False,WFHTTPBodyType='File',WFRequestVariable=ek(U[2],'Contents of URL'),UUID=U[3]),
 is_('conditional',GroupingIdentifier=U[4],WFControlFlowMode=2)]
plistlib.dump({'WFWorkflowClientVersion':'2302.0.4','WFWorkflowMinimumClientVersion':900,'WFWorkflowMinimumClientVersionString':'900','WFWorkflowIcon':{'WFWorkflowIconStartColor':4282601983,'WFWorkflowIconGlyphNumber':59511},
 'WFWorkflowImportQuestions':[],'WFWorkflowTypes':[],'WFWorkflowInputContentItemClasses':[],'WFWorkflowOutputContentItemClasses':[],'WFWorkflowHasOutputFallback':False,'WFWorkflowActions':akis},open(sys.argv[1],'wb'),fmt=plistlib.FMT_BINARY)
