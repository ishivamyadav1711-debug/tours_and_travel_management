from .person import Person


class TravelAgent(Person):
    _total_agents: int = 0

    def __init__(
        self,
        agent_id: str,
        name: str,
        email: str,
        mobile_number: str,
        employee_id: str = "",
        department: str = "Operations",
        experience_years: int = 0,
        specialization: str = "",
    ):
        super().__init__(agent_id, name, email, mobile_number)
        self._employee_id: str = employee_id
        self._department: str = department
        self._experience_years: int = experience_years
        self._specialization: str = specialization
        self.__sales_count: int = 0
        self.__revenue_generated: float = 0.0
        TravelAgent._total_agents += 1

    @property
    def employee_id(self) -> str:
        return self._employee_id

    @property
    def department(self) -> str:
        return self._department

    @property
    def experience_years(self) -> int:
        return self._experience_years

    @property
    def specialization(self) -> str:
        return self._specialization

    @property
    def sales_count(self) -> int:
        return self.__sales_count

    @property
    def revenue_generated(self) -> float:
        return self.__revenue_generated

    def record_sale(self, amount: float) -> None:
        self.__sales_count += 1
        self.__revenue_generated += amount

    @classmethod
    def get_total_agents(cls) -> int:
        return cls._total_agents

    def display_details(self) -> str:
        return (
            f"{'='*50}\n"
            f"  TRAVEL AGENT PROFILE\n"
            f"{'='*50}\n"
            f"  Agent ID       : {self.person_id}\n"
            f"  Name           : {self._name}\n"
            f"  Email          : {self._email}\n"
            f"  Mobile         : {self._mobile_number}\n"
            f"  Employee ID    : {self._employee_id}\n"
            f"  Department     : {self._department}\n"
            f"  Experience     : {self._experience_years} years\n"
            f"  Specialization : {self._specialization}\n"
            f"  Total Sales    : {self.__sales_count}\n"
            f"  Revenue Gen.   : ₹{self.__revenue_generated:,.2f}\n"
            f"{'='*50}"
        )

    def update_details(self, **kwargs) -> None:
        if "name" in kwargs:
            self.name = kwargs["name"]
        if "email" in kwargs:
            self.email = kwargs["email"]
        if "mobile_number" in kwargs:
            self.mobile_number = kwargs["mobile_number"]
        if "department" in kwargs:
            self._department = kwargs["department"]
        if "experience_years" in kwargs:
            self._experience_years = int(kwargs["experience_years"])
        if "specialization" in kwargs:
            self._specialization = kwargs["specialization"]

    def __str__(self) -> str:
        return f"TravelAgent({self.person_id}) — {self._name} | {self._department}"

    def __repr__(self) -> str:
        return (
            f"TravelAgent(agent_id={self.person_id!r}, name={self._name!r}, "
            f"dept={self._department!r})"
        )
