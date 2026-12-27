# Role check messages
STUDENT_REQUIRED = "Da biste koristili bota, morate biti autorizovani student. Pošaljite /register da dobijete kod koji ćete dati administratoru."
ADMIN_REQUIRED = "Ova komanda je dostupna samo administratorima."
SUPERADMIN_REQUIRED = "Ova komanda je dostupna samo superadministratorima."
UNAUTHORIZED = "Niste ovlašćeni."

# User Service messages
ADD_ADMIN_NO_PERM = "Nemate ovlašćenje za dodavanje administratora."
ALREADY_ADMIN = "Ovaj korisnik je već administrator."
ADD_ADMIN_SUCCESS = "Korisnik {user_id} je dodat kao administrator."

ADD_STUDENT_NO_PERM = "Nemate ovlašćenje za dodavanje studenata."
ALREADY_STUDENT = "Ovaj korisnik je već student."
ADD_STUDENT_SUCCESS = "Korisnik {user_id} je dodat kao student sa brojem indeksa {student_id}."
INVALID_STUDENT_ID = "Nevalidan format broja indeksa ili nepoznat studijski program. Primer: RA 150/2024"
STUDENT_ID_TAKEN = "Ovaj broj indeksa je već registrovan."
INVALID_CODE = "Nevalidan registracioni kod."
CODE_EXPIRED = "Registracioni kod je istekao."
ALREADY_REGISTERED = "Vaš Telegram nalog je već povezan sa brojem indeksa."
REGISTRATION_CODE_GENERATED = "Vaš jednokratni kod je: {code}\nKod važi {minutes} minuta. Dajte ovaj kod administratoru zajedno sa svojim indeksom za autorizaciju."

REMOVE_USER_NO_PERM = "Nemate ovlašćenje za uklanjanje korisnika."
REMOVE_SUPERADMIN_ERROR = "Ne možete ukloniti superadministratora!"
REMOVE_USER_SUCCESS = "Korisnik {user_id} je uklonjen."
REMOVE_STUDENT_SUCCESS = "Student sa indeksom {student_id} (Telegram ID: {user_id}) je uklonjen."
STUDENT_NOT_FOUND = "Student sa tim brojem indeksa nije pronađen."

# Topic Service messages
LIMIT_REACHED = "Možete dodati najviše 2 teme."
TOPIC_EXISTS = "Ova tema već postoji!"
TOPIC_ADDED = "Tema '{title}' je dodata!"
VOTE_ADDED = "Glasali ste za temu '{title}'!"
VOTE_REMOVED = "Uklonili ste glas sa teme '{title}'."

# Handler usage messages
USAGE_ADDADMIN = "Upotreba: /addadmin <user_id>"
USAGE_ADDSTUDENT = "Upotreba: /addstudent <index> <kod>"
USAGE_REMOVEUSER = "Upotreba: /removeuser <user_id>"
USAGE_REMOVESTUDENT = "Upotreba: /removestudent <index>"
USAGE_TOPICINFO = "Upotreba: /topicinfo <naslov>"
INVALID_USER_ID = "Nevalidan ID korisnika."

# Topic Handler prompts
PROMPT_TITLE = "Unesite naslov nove teme (ili /cancel za prekid):"
PROMPT_DESCRIPTION = "Unesite opis teme (ili pošaljite /skip ako ne želite opis):"
PROMPT_SOURCES = (
    "Sada možete poslati linkove (URL) ili dokumente.\n"
    "Možete poslati više njih jedan za drugim.\n"
    "Kada završite, pošaljite /done."
)
SOURCE_ADDED_URL = "Link dodat. Možete poslati još ili /done."
SOURCE_ADDED_DOC = "Dokument '{name}' dodat. Možete poslati još ili /done."
INVALID_URL = "To ne liči na link. Pošaljite validan URL (počinje sa http) ili dokument, ili /done."
INVALID_SOURCE = "Molim vas pošaljite link ili dokument, ili /done."
TOPIC_CANCELLED = "Dodavanje teme je otkazano."
NO_TOPICS = "Još uvek nema tema."
TOPICS_CLEARED = "Sve teme i glasovi su obrisani."
DOC_SENDING = "Slanje dokumenta..."
DOC_NOT_FOUND = "Dokument nije pronađen."
