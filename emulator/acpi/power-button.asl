DefinitionBlock ("", "DSDT", 2, "PWRLAB", "SYNTHETC", 1)
{
    Device (PWRB)
    {
        Name (_HID, EisaId ("PNP0C0C"))
    }
    Name (CNT0, Zero)
    Method (LGPA, 1, Serialized)
    {
        If (Arg0 == 0x02)
        {
            Notify (PWRB, 0x80)
            Increment (CNT0)
        }
    }
    Method (TEST, 1, Serialized)
    {
        Store (Zero, CNT0)
        If (Arg0 == 0x18)
        {
            LGPA (0x02)
        }
        Return (CNT0)
    }
}
