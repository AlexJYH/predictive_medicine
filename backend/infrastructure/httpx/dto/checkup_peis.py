from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import ConfigDict, Field

from backend.common.model.contract_model import ContractModel


class CheckupPeisPersonDTO(ContractModel):
    """体检人查询接口返回的完整主记录。"""

    model_config = ConfigDict(extra="ignore")

    checkup_id: str = Field(alias="sglcheckid")
    name: str | None = None
    errMsg: str | None = None
    sex: str | None = None
    sexName: str | None = None
    nationid: str | None = None
    nationalityid: str | None = None
    homephone: str | None = None
    officephone: str | None = None
    mobilephone: str | None = None
    email: str | None = None
    idcardtype: str | None = None
    idcardtypeName: str | None = None
    idcard: str | None = None
    birthdate: datetime | None = None
    age: int | None = None
    marry: str | None = None
    marryName: str | None = None
    bloodtype: str | None = None
    order_id: str | None = Field(default=None, alias="orderid")
    groupid: str | None = None
    enterprice: str | None = None
    deptno: str | None = None
    empno: str | None = None
    resid: str | None = None
    checktype: str | None = None
    checkTypeName: str | None = None
    registdept: str | None = None
    createdate: datetime | None = None
    registered_at: datetime | None = Field(default=None, alias="registdate")
    recoverdate: datetime | None = None
    needrpt: str | None = None
    needaudit: str | None = None
    hasmanual: str | None = None
    checkup_status: str | None = Field(default=None, alias="checkstatus")
    rptserve: str | None = None
    operator: str | None = None
    ishistory: str | None = None
    operatedate: datetime | None = None
    operatedept: str | None = None
    registorid: str | None = None
    registorname: str | None = None
    upflag: str | None = None
    fnote: str | None = None
    frptno: str | None = None
    needmanual: str | None = None
    ethnicid: str | None = None
    zipcode: str | None = None
    address: str | None = None
    rptserveaddr: str | None = None
    bookid: str | None = None
    nameinitialcapital: str | None = None
    namespell: str | None = None
    takerptdate: datetime | None = None
    myrowid: str | None = None
    fsenddirect: str | None = None
    membertype: str | None = None
    picturepath: str | None = None
    signpath: str | None = None
    needpicture: str | None = None
    isgenok: str | None = None
    infectious: str | None = None
    webcount: str | None = None
    webpwd: str | None = None
    registdate2: datetime | None = None
    checkstatus2: str | None = None
    checkattribute: str | None = None
    replacesglcheckid: str | None = None
    orisglcheckid: str | None = None
    firststation: str | None = None
    recmder: str | None = None
    recmder2: str | None = None
    checkup_type: str | None = Field(default=None, alias="sgltype")
    sgltypeName: str | None = None
    ageBigen: str | None = None
    ageEnd: str | None = None
    orderishistory: str | None = None
    groupName: str | None = None
    orderName: str | None = None
    checkStatusName: str | None = None
    resname: str | None = None
    operatorName: str | None = None
    questionNaireId: str | None = None
    intSgltype: int | None = None
    ischecked: str | None = None
    isadd: bool | None = None
    isRegister: str | None = None
    file: str | None = None
    signfile: str | None = None
    barcodePrint: list[dict[str, Any]] | None = None
    chargetype: str | None = None
    isForce: bool | None = None
    isAllowDel: bool | None = None
    replaceFlag: bool | None = None
    replaceIcon: str | None = None
    nextStation: str | None = None
    firstStationStatus: bool | None = None
    replaceMan: str | None = None
    deletable: bool | None = Field(default=None, alias="del")
    fixedgroupprice: str | None = None
    grpdispprice: str | None = None
    grouptype: str | None = None
    archiveid: str | None = None
    replacesglcheckid2: str | None = None
    orisglcheckid2: str | None = None
    firstsglcheckid: str | None = None
    reservedate: datetime | None = None
    createid: str | None = None
    personizedorderid: str | None = None
    analyzedate: datetime | None = None
    auditedate: datetime | None = None
    saveChargeFlag: bool | None = None
    chargesalemodules: list[dict[str, Any]] | None = None
    amount: Decimal | None = None
    birth: str | None = None
    ohsoperator: str | None = None
    factor2jobfidstr: str | None = None
    factor2jobfidlist: list[str] | None = None
    sgltype2: str | None = None
    sgltype2Name: str | None = None
    professional: str | None = None
    lengthofservicesnian: str | None = None
    lengthofservicesyue: str | None = None
    lengthofrisknian: str | None = None
    lengthofriskyue: str | None = None
    ohsoccupationalhistorylistVO: list[dict[str, Any]] | None = None
    medicalhealthcardno: str | None = None
    medicalhealthcardtype: str | None = None
    wtxyxmfs: str | None = None
    jobstatus: str | None = None
    isrecheck: str | None = None
    riskfactors: str | None = None
    isordername: str | None = None
    qrcodeurl: str | None = None
    payno: str | None = None
    synchronizePaymentStatus: bool | None = None
    pepatpatientid: str | None = None
    patientnumber: str | None = None
    splitflag: bool | None = None
    islocked: str | None = None
    firstoperator: str | None = None
    recyleoperator: str | None = None
    recyleoperatorName: str | None = None
    createname: str | None = None
    reportprint: str | None = None
    reportprintname: str | None = None
    drawreporttime: datetime | None = None
    registdeptname: str | None = None
    saveAndRegister: str | None = None
    reportday: int | None = None
    occupation: str | None = None
    bindpatientidstatus: str | None = None
