from datetime import date
from .models import Car,Driver,DrivingLicense,Ownership
DRIVERS=[("Олег Иванов","4500000001",date(1990,4,12)),("Анна Петрова","4500000002",date(1987,9,3)),("Илья Смирнов","4500000003",date(1995,1,21)),("Мария Соколова","4500000004",date(1992,6,8)),("Павел Кузнецов","4500000005",date(1985,11,14)),("Олег Орлов","4500000006",date(1998,2,6)),("Елена Волкова","4500000007",date(1991,12,1))]
CARS=[("Toyota","Corolla","красный","А001АА"),("Toyota","Camry","чёрный","А002АА"),("Lada","Vesta","красный","А003АА"),("Kia","Rio","белый","А004АА"),("Hyundai","Solaris","синий","А005АА"),("Skoda","Octavia","серый","А006АА")]
def load():
 drivers=[]
 for i,(name,passport,birth) in enumerate(DRIVERS,1):
  d,_=Driver.objects.update_or_create(passport_number=passport,defaults={"full_name":name,"date_of_birth":birth})
  DrivingLicense.objects.update_or_create(driver=d,defaults={"number":f"77 00 {i:06d}","issued_at":date(2012+i,(i%12)+1,(i%27)+1),"expires_at":date(2032+i,(i%12)+1,(i%27)+1),"categories":"B"})
  drivers.append(d)
 cars=[]
 for make,model,color,plate in CARS:
  c,_=Car.objects.update_or_create(registration_number=plate,defaults={"make":make,"model":model,"color":color})
  cars.append(c)
 pairs=[(0,0),(0,1),(1,2),(1,3),(2,0),(3,4),(4,5),(5,1),(6,2),(6,3)]
 for n,(di,ci) in enumerate(pairs,1):
  Ownership.objects.get_or_create(driver=drivers[di],car=cars[ci],started_at=date(2018+n,(n%12)+1,10),defaults={"contract_number":f"ДКП-{n:03d}"})
 return len(drivers),len(cars),len(pairs)
