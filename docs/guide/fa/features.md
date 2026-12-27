# تجربه · امکانات

[معرفی](index.md) · **امکانات** · [دستیار و عامل‌ها](agents.md) · [رابط‌ها](interfaces.md) · [راه‌اندازی](deployment.md) · [English](../en/features.md)

راهنمایی پیدا کنید که تجربهٔ ورود به نقش هدف شما را دارد. ساعت‌ها را با منطقهٔ زمانی خود بسنجید، شرایط جلسه را بخوانید و یک نمونه برای گفت‌وگو آماده کنید.

<p align="center"><img src="../figures/features.svg" alt="آغاز کار و راهنماها" width="496"></p>

| راهنما | پیش از شروع |
| --- | --- |
| [پیدا کردن منتور مناسب](features.md#topic-find-mentor) | دیدن منتورها حساب نمی‌خواهد. برای گرفتن پیشنهاد یا رزرو، با حساب رسانا وارد شوید. |
| [رزرو جلسه](features.md#topic-book-session) | اول وارد شوید. هزینهٔ جلسهٔ پولی از فضای کاری‌ای در رسانا پرداخت می‌شود که تجربه در آن فعال است؛ جلسهٔ رایگان به آن نیاز ندارد. |
| [آمادگی برای جلسه](features.md#topic-prepare-session) | یک جلسهٔ رزروشده لازم است که هنوز شروع نشده باشد. |
| [ورود به جلسه و پایان آن](features.md#topic-join-session) | جلسه از ۱۵ دقیقه قبل از شروع باز می‌شود. از صفحهٔ خود جلسه وارد شوید، چون حضور شما همان‌جا ثبت می‌شود. |
| [لغو جلسه و بازگشت پول](features.md#topic-cancel-refund) | ببینید تا شروع جلسه چقدر مانده است؛ مبلغ بازگشتی به آن بستگی دارد. |
| [یک سؤال کوتاه بپرسید](features.md#topic-ask-question) | منتوری را انتخاب کنید که سؤال کوتاه قبول می‌کند؛ در صفحه‌اش دکمهٔ «سؤال بپرسید» هست. |
| [شرکت در جلسهٔ گروهی](features.md#topic-group-session) | جلسهٔ گروهی یک منتور و تا ۲۰ نفر دارد. برای ثبت‌نام وارد شوید. |
| [منتور شدن](features.md#topic-become-mentor) | توضیح کوتاهی دربارهٔ کارتان آماده کنید و اگر می‌خواهید درآمد داشته باشید، شمارهٔ شبا را هم. |
| [مدیریت ساعت‌ها و درآمد](features.md#topic-mentor-hours-earnings) | پروفایل منتور لازم است. |
| [اطلاعات، تقویم و امنیت شما](features.md#topic-privacy-safety) | باید وارد حساب شده باشید. |

![تجربه](../../images/workspace.png)

تجربه وقت‌های آزاد، رزروها و وضعیت جلسه را نگه می‌دارد. زمان و وضعیت پرداخت را پیش از ورود ببینید. پیشنهاد زمان به‌تنهایی رزرو نیست.

<a id="topic-find-mentor"></a>

## پیدا کردن منتور مناسب

<p align="center"><img src="../figures/guide-find-mentor.svg" alt="پیدا کردن منتور مناسب" width="496"></p>

دیدن منتورها حساب نمی‌خواهد. برای گرفتن پیشنهاد یا رزرو، با حساب رسانا وارد شوید.

### مراحل انجام

1. منتورها را باز کنید و با موضوع، مهارت یا نام جست‌وجو کنید.
2. برای انتخاب سریع‌تر، «کمکم کن انتخاب کنم» را باز کنید، بگویید در چه کاری کمک می‌خواهید و حداکثر چقدر می‌خواهید هزینه کنید، و «پیشنهاد منتور» را بزنید.

### نمونهٔ عملی

مینا هفتهٔ آینده مصاحبهٔ طراحی دارد و برای یک نمونه‌کار بازخورد می‌خواهد. در بخش کمک برای انتخاب منتور، هدفش و سقف بودجه‌اش را می‌نویسد.

دلیل هر پیشنهاد را بخوانید. صفحهٔ منتوری را که نمونه‌کار بررسی می‌کند باز کنید و ببینید قبل از مصاحبه وقت آزاد دارد یا نه.

### بررسی نتیجه

تا پنج منتور با دلیل می‌بینید. اگر کسی مناسب نبود، جور دیگری بنویسید یا بودجه را بیشتر کنید. در صفحهٔ هر منتور با «وقتی زمانی خالی شد خبرم کن» یک بار به شما خبر می‌دهیم.

> **نکتهٔ کاربردی**
>
> اگر منتور مناسب را پیدا کرده‌اید اما زمانی نمی‌بینید، در همان نمایه درخواست اطلاع‌رسانی زمان‌های تازه را ثبت کنید. این درخواست جلسه‌ای رزرو نمی‌کند.

### رابط‌ها و ابزارهای این کار

- [`POST /v1/mentors/guided-match`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fmentors%2Fguided-match)
- [`GET /v1/mentors/{mentor_id}`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fmentors%2F%7Bmentor_id%7D)
- [`GET /v1/mentors/{mentor_id}/availability`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fmentors%2F%7Bmentor_id%7D%2Favailability)
- [`tajrobe.match_mentors`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.match_mentors)
- [`tajrobe.get_mentor_slots`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.get_mentor_slots)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/find-mentor) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-book-session"></a>

## رزرو جلسه

<p align="center"><img src="../figures/guide-book-session.svg" alt="رزرو جلسه" width="496"></p>

اول وارد شوید. هزینهٔ جلسهٔ پولی از فضای کاری‌ای در رسانا پرداخت می‌شود که تجربه در آن فعال است؛ جلسهٔ رایگان به آن نیاز ندارد.

### مراحل انجام

1. در صفحهٔ منتور یک جلسه انتخاب کنید، «دیدن زمان‌های آزاد» را باز کنید و «این زمان را برایم نگه دار» را بزنید.
2. زمان ده دقیقه برای شما می‌ماند.
3. بنویسید از جلسه چه می‌خواهید، اگر لازم است تا پنج فایل اضافه کنید و «ادامه و پرداخت» یا «رزرو رایگان» را بزنید.

### نمونهٔ عملی

سام برای تمرین توضیح تغییر شغلش یک جلسهٔ رایگان ۳۰ دقیقه‌ای در روز سه‌شنبه انتخاب می‌کند. زمان را نگه می‌دارد، هدف را می‌نویسد و رزرو رایگان را کامل می‌کند.

در «جلسه‌ها» دنبال وقت سه‌شنبه بگردید. اگر فقط مهلت ده‌دقیقه‌ای گرفته‌اید و آن هم گذشته، پیش از برنامه‌ریزی دوباره وقت‌های آزاد را ببینید.

### بررسی نتیجه

جلسه در بخش جلسه‌ها دیده می‌شود. جلسهٔ پولی با تأیید پرداخت از طرف رسانا قطعی می‌شود و این کار ممکن است یک دقیقه طول بکشد. اگر ده دقیقه تمام شد، دوباره زمان انتخاب کنید؛ پولی کم نشده است.

> **نکتهٔ کاربردی**
>
> اگر بعد از پرداخت صفحه جلو نرفت، پیش از پرداخت دوباره، در بخش جلسه‌ها وضعیت رزرو را بررسی کنید.

### رابط‌ها و ابزارهای این کار

- [`POST /v1/holds`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fholds)
- [`POST /v1/bookings`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings)
- [`GET /v1/bookings`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings)
- [`tajrobe.book_session`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=outward+tajrobe.book_session)
- [`tajrobe.list_my_sessions`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.list_my_sessions)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/book-session) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-prepare-session"></a>

## آمادگی برای جلسه

<p align="center"><img src="../figures/guide-prepare-session.svg" alt="آمادگی برای جلسه" width="496"></p>

یک جلسهٔ رزروشده لازم است که هنوز شروع نشده باشد.

### مراحل انجام

1. جلسه را باز کنید و «آمادگی برای جلسه» را پر کنید: الان در چه وضعی هستید و حداکثر هفت سؤال، از مهم‌ترین. «پیشنهاد سؤال با هوش مصنوعی» از هدف جلسه سؤال می‌سازد؛ هر کدام را پسندیدید نگه دارید و ذخیره کنید.

### نمونهٔ عملی

مینا پیش از بررسی نمونه‌کار می‌نویسد که طراحی جدید اجرا شده ولی هنوز آمار استفاده ندارد. سؤال «چطور نشان بدهم چه چیزی تغییر کرده؟» را اول فهرست می‌گذارد.

آمادگی جلسه را ذخیره کنید و جلسه را دوباره باز کنید. سؤال اول باید دربارهٔ تغییر طراحی باشد. پرسش‌های پیشنهادی دربارهٔ آماری را که مینا ندارد کنار بگذارید.

### بررسی نتیجه

منتور آن را قبل از جلسه می‌خواند و تا شروع جلسه می‌توانید تغییرش دهید. سؤال‌های پیشنهادی فقط بعد از ذخیره به منتور می‌رسد.

> **نکتهٔ کاربردی**
>
> اگر سؤال انتخابی را نمی‌بینید، پیش از شروع جلسه بخش آمادگی را باز کنید و ببینید آیا آن سؤال در میان هفت سؤال شما ذخیره شده است.

### رابط‌ها و ابزارهای این کار

- [`GET /v1/bookings/{booking_id}`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings%2F%7Bbooking_id%7D)
- [`POST /v1/bookings/{booking_id}/preparation/draft`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fpreparation%2Fdraft)
- [`PUT /v1/bookings/{booking_id}/preparation`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=put+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fpreparation)
- [`tajrobe.suggest_session_questions`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.suggest_session_questions)
- [`tajrobe.prepare_session`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=outward+tajrobe.prepare_session)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/prepare-session) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-join-session"></a>

## ورود به جلسه و پایان آن

<p align="center"><img src="../figures/guide-join-session.svg" alt="ورود به جلسه و پایان آن" width="496"></p>

جلسه از ۱۵ دقیقه قبل از شروع باز می‌شود. از صفحهٔ خود جلسه وارد شوید، چون حضور شما همان‌جا ثبت می‌شود.

### مراحل انجام

1. «ورود به جلسه» و سپس «باز کردن جلسه» را بزنید.
2. اگر اینترنت مشکل داشت، «مشکل اینترنت» جلسه را یک بار رایگان به زمان آزاد دیگری می‌برد.
3. اگر ۱۵ دقیقه بعد از شروع طرف مقابل نیامد، «طرف مقابل نیامد» را بزنید.

### نمونهٔ عملی

نیکا و منتور هر دو وارد جلسه شده‌اند ولی صدای هم را نمی‌شنوند. با گزینهٔ مشکل اتصال، وقت آزاد دیگری را که برای هر دو مناسب است انتخاب می‌کنند.

قبل از ورود به تماس، زمان تازه را روی همان رزرو ببینید. جابه‌جایی رایگان یک بار ممکن است و چون هر دو حاضر بوده‌اند، غیبت ثبت نکنید.

### بررسی نتیجه

بعد از «تمام کردن جلسه» هر دو ۲۴ ساعت فرصت اعتراض دارید و تا وقتی تیم رسانا تصمیم نگیرد پول جابه‌جا نمی‌شود. یادداشت و قدم‌های بعدی منتور در همان صفحه می‌آید.

> **نکتهٔ کاربردی**
>
> اگر مستقیماً پیوند قدیمی جلسه را باز کردید، به صفحهٔ همان جلسه برگردید و از دکمهٔ ورود استفاده کنید تا حضورتان ثبت شود.

### رابط‌ها و ابزارهای این کار

- [`POST /v1/bookings/{booking_id}/join`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fjoin)
- [`POST /v1/bookings/{booking_id}/connection-problem`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fconnection-problem)
- [`GET /v1/bookings/{booking_id}`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings%2F%7Bbooking_id%7D)
- [`tajrobe.join_session`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=critical+tajrobe.join_session)
- [`tajrobe.report_connection_problem`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=outward+tajrobe.report_connection_problem)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/join-session) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-cancel-refund"></a>

## لغو جلسه و بازگشت پول

<p align="center"><img src="../figures/guide-cancel-refund.svg" alt="لغو جلسه و بازگشت پول" width="496"></p>

ببینید تا شروع جلسه چقدر مانده است؛ مبلغ بازگشتی به آن بستگی دارد.

### مراحل انجام

1. جلسه را باز کنید، «لغو جلسه» را بزنید و دلیل را بنویسید.
2. اگر منتور زمان‌های دیگری پیشنهاد داد، یکی را انتخاب کنید یا «هیچ‌کدام مناسب نیست» را بزنید.

### نمونهٔ عملی

جلسهٔ آرمان جمعه ظهر است. صبح چهارشنبه می‌فهمد همان ساعت شیفت کاری دارد و با ذکر دلیل جلسه را لغو می‌کند.

بیش از ۲۴ ساعت مانده بوده، پس مبلغ بازگشت را در رزرو لغوشده با کل مبلغ مقایسه کنید. برای اطمینان از دریافت پول، واریز بانکی را هم جداگانه بررسی کنید.

### بررسی نتیجه

تا ۲۴ ساعت قبل از شروع، کل مبلغ و بعد از آن نصف مبلغ برمی‌گردد. اگر منتور لغو کند یا نیاید، کل مبلغ برمی‌گردد. مبلغ در صفحهٔ جلسه نوشته می‌شود و رسانا آن را به حساب بانکی واریز می‌کند.

> **نکتهٔ کاربردی**
>
> اگر زمان‌های پیشنهادی منتور مناسب نیست، در صفحهٔ جلسه گزینهٔ «هیچ‌کدام مناسب نیست» را بزنید. وضعیت تازه و مبلغ بازگشت را همان‌جا بررسی کنید.

### رابط‌ها و ابزارهای این کار

- [`POST /v1/bookings/{booking_id}/cancel`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fbookings%2F%7Bbooking_id%7D%2Fcancel)
- [`GET /v1/bookings/{booking_id}`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings%2F%7Bbooking_id%7D)
- [`tajrobe.cancel_session`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=outward+tajrobe.cancel_session)
- [`tajrobe.get_session`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.get_session)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/cancel-refund) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-ask-question"></a>

## یک سؤال کوتاه بپرسید

<p align="center"><img src="../figures/guide-ask-question.svg" alt="یک سؤال کوتاه بپرسید" width="496"></p>

منتوری را انتخاب کنید که سؤال کوتاه قبول می‌کند؛ در صفحه‌اش دکمهٔ «سؤال بپرسید» هست.

### مراحل انجام

1. سؤال را بنویسید یا «ضبط» را بزنید و بگویید.
2. سپس «ارسال رایگان سؤال» یا «ادامه و پرداخت» را بزنید.

### نمونهٔ عملی

تارا پیش از بازبینی نمونه‌کارش یک سؤال دارد. از منتوری که پرسش متنی می‌پذیرد می‌پرسد «کدام قسمت این مطالعهٔ موردی را اول توضیح بدهم؟»

همان مورد را در «پرسش‌ها» باز کنید و پاسخ را بخوانید یا پخش کنید. اگر پرسش پولی پس از ۷۲ ساعت بی‌پاسخ مانده، وضعیت بازگشت هزینه را ببینید.

### بررسی نتیجه

جواب نوشته یا صوتی تا ۷۲ ساعت در بخش سؤال‌ها می‌آید. اگر منتور قبول نکند یا ۷۲ ساعت بدون جواب بگذرد، مبلغ پرداختی برمی‌گردد.

> **نکتهٔ کاربردی**
>
> اگر دکمهٔ سؤال در نمایهٔ منتور نیست، ببینید آیا پاسخ کوتاه ارائه می‌دهد. برای یک پرسش کوتاه، منتوری را انتخاب کنید که سؤال می‌پذیرد.

### رابط‌ها و ابزارهای این کار

- [`POST /v1/questions`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fquestions)
- [`GET /v1/questions`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fquestions)
- [`GET /v1/questions/{question_id}`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fquestions%2F%7Bquestion_id%7D)
- [`tajrobe.ask_question`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=outward+tajrobe.ask_question)
- [`tajrobe.get_question`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.get_question)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/ask-question) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-group-session"></a>

## شرکت در جلسهٔ گروهی

<p align="center"><img src="../figures/guide-group-session.svg" alt="شرکت در جلسهٔ گروهی" width="496"></p>

جلسهٔ گروهی یک منتور و تا ۲۰ نفر دارد. برای ثبت‌نام وارد شوید.

### مراحل انجام

1. در جلسه‌های گروهی موضوع، توضیح یا نام منتور را جست‌وجو کنید.
2. با فیلتر قیمت یا «دارای جای خالی» جلسه‌هایی را پیدا کنید که هنوز شروع نشده‌اند و جا دارند.
3. با تغییر صفحه فیلترها حفظ می‌شوند.
4. جلسه را باز کنید و «ثبت‌نام در جلسه» یا «ادامه و پرداخت» را بزنید.
5. همان‌جا می‌توانید سؤالی هم برای منتور بگذارید.

### نمونهٔ عملی

کیان جلسه‌های گروهی پایتون را به موارد دارای جای خالی محدود می‌کند. جلسهٔ بازبینی کد را باز می‌کند، زمان شروع را می‌بیند و یک جا می‌گیرد.

پیش از رزرو دوباره، به همان جلسه برگردید و وضعیت جای خود را ببینید. اگر پیوند تماس هنوز نیست، بعد از اینکه منتور آن را اضافه کرد دوباره به صفحه سر بزنید.

### بررسی نتیجه

لینک جلسه بعد از ثبت منتور در همان صفحه می‌آید. اگر تا ۲۴ ساعت قبل ثبت‌نام را لغو کنید، همهٔ پول برمی‌گردد و بعد از آن نصفش. اگر منتور لغو کند، کل مبلغ به همه برمی‌گردد.

> **نکتهٔ کاربردی**
>
> اگر جلسه‌ای دیگر در نتیجه‌ها نیست، فیلتر ظرفیت آزاد را بردارید و ببینید جلسه شروع شده یا ظرفیت آن پر شده است.

### رابط‌ها و ابزارهای این کار

- [`GET /v1/office-hours`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Foffice-hours)
- [`POST /v1/office-hours/{office_hour_id}/register`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Foffice-hours%2F%7Boffice_hour_id%7D%2Fregister)
- [`GET /v1/office-hours/{office_hour_id}/seat`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Foffice-hours%2F%7Boffice_hour_id%7D%2Fseat)
- [`tajrobe.list_group_sessions`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.list_group_sessions)
- [`tajrobe.get_my_group_seat`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.get_my_group_seat)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/group-session) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-become-mentor"></a>

## منتور شدن

<p align="center"><img src="../figures/guide-become-mentor.svg" alt="منتور شدن" width="496"></p>

توضیح کوتاهی دربارهٔ کارتان آماده کنید و اگر می‌خواهید درآمد داشته باشید، شمارهٔ شبا را هم.

### مراحل انجام

1. «منتور شوید» را باز کنید و پروفایل را پر کنید.
2. انتخاب کنید شرکت با نام دیده شود، فقط صنعت آن، یا پنهان بماند.
3. سپس خدمات خود را با مدت و هزینه و بعد ساعت‌های هفتگی را اضافه کنید.
4. هزینهٔ صفر یعنی رایگان.

### نمونهٔ عملی

تارا برای عصرهای دوشنبه بررسی رایگان ۳۰ دقیقه‌ای نمونه‌کار تعریف می‌کند. نمایش صنعت را انتخاب می‌کند تا نام کارفرمایش خصوصی بماند و بعد خدمت و ساعت‌ها را وارد می‌کند.

صفحهٔ تارا را از دید مراجعه‌کننده باز کنید. باید صنعت دیده شود، نام کارفرما پنهان باشد و مدت و هزینهٔ بررسی مطابق انتخاب تارا باشد.

### بررسی نتیجه

از این پس دیگران شما را پیدا می‌کنند و در همان ساعت‌ها رزرو می‌کنند. اگر لینک جلسه را خالی بگذارید برای هر جلسه یک اتاق جیتسی ساخته می‌شود؛ یا لینک گوگل‌میت، زوم یا تیمز خود را بگذارید. با تأیید ایمیل کاری نشان می‌گیرید.

> **نکتهٔ کاربردی**
>
> اگر نمایه آماده است اما مراجعان نمی‌توانند رزرو کنند، بررسی کنید مدت خدمت انتخابی همراه با فاصلهٔ میان جلسه‌ها در ساعت‌های هفتگی جا شود.

### رابط‌ها و ابزارهای این کار

- [`POST /v1/mentors/me`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fmentors%2Fme)
- [`POST /v1/offerings`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Fofferings)
- [`PUT /v1/mentors/me/availability`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=put+%2Fv1%2Fmentors%2Fme%2Favailability)
- [`tajrobe.get_my_mentor_profile`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.get_my_mentor_profile)
- [`tajrobe.get_my_mentor_hours`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.get_my_mentor_hours)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/become-mentor) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-mentor-hours-earnings"></a>

## مدیریت ساعت‌ها و درآمد

<p align="center"><img src="../figures/guide-mentor-hours-earnings.svg" alt="مدیریت ساعت‌ها و درآمد" width="496"></p>

پروفایل منتور لازم است.

### مراحل انجام

1. در ساعت‌های هفتگی زمان‌ها، استراحت بین جلسه‌ها، حداکثر جلسه در روز و روزهای تعطیل را تعیین کنید.
2. برای مدت طولانی‌تر، در پروفایل «در مرخصی هستم» را روشن کنید و تاریخ بازگشت را بگذارید.
3. درآمد هر جلسه در بخش درآمد است.

### نمونهٔ عملی

رضا پیش از سفر حالت «در مرخصی هستم» را روشن می‌کند و تاریخ بازگشت می‌گذارد. از قبل یک رزرو برای پنجشنبه دارد و دیروز یک جلسهٔ پولی را تمام کرده است.

رضا هنوز باید برای رزرو پنجشنبه برنامه‌ریزی کند. پس از مهلت ۲۴ ساعتهٔ اعتراض، جلسهٔ دیروز را در درآمدها پیدا کنید و سهم رضا و وضعیت واریز را ببینید.

### بررسی نتیجه

در مرخصی کسی شما را پیدا یا رزرو نمی‌کند و جلسه‌های ثبت‌شده می‌ماند. هر درآمد بعد از ۲۴ ساعت مهلت اعتراض، با سهم رسانا، سهم شما و وضعیت واریز دیده می‌شود.

> **نکتهٔ کاربردی**
>
> اگر حالت غیبت را فعال کرده‌اید، رزروهای آینده را جداگانه مرور کنید. جلسه‌هایی که پیش‌تر رزرو شده‌اند در تقویم شما باقی می‌مانند.

### رابط‌ها و ابزارهای این کار

- [`PUT /v1/mentors/me`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=put+%2Fv1%2Fmentors%2Fme)
- [`GET /v1/bookings`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fbookings)
- [`GET /v1/mentors/me/earnings`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fmentors%2Fme%2Fearnings)
- [`tajrobe.list_my_sessions`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.list_my_sessions)
- [`tajrobe.list_my_earnings`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=read+tajrobe.list_my_earnings)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/mentor-hours-earnings) · [همهٔ قابلیت‌ها](features.md)

<a id="topic-privacy-safety"></a>

## اطلاعات، تقویم و امنیت شما

<p align="center"><img src="../figures/guide-privacy-safety.svg" alt="اطلاعات، تقویم و امنیت شما" width="496"></p>

باید وارد حساب شده باشید.

### مراحل انجام

1. حساب را باز کنید تا همهٔ اطلاعاتی را که تجربه از شما دارد دریافت یا حذف کنید، یا لینک خصوصی تقویم را کپی کنید.
2. برای گزارش منتور، در صفحهٔ او «گزارش یا مسدود کردن» را بزنید.
3. اگر او را مسدود کنید، به‌جای گزینه‌های رزرو، «رفع مسدودیت» نمایش داده می‌شود.
4. رفع مسدودیت گزارش شما را حذف نمی‌کند.

### نمونهٔ عملی

منتوری از سام درخواست نامناسبی کرده است. سام در صفحهٔ منتور اتفاق را شرح می‌دهد، گزارش می‌فرستد و مسدود کردن را هم انتخاب می‌کند.

صفحهٔ همان منتور را دوباره باز کنید. به جای گزینه‌های رزرو باید «رفع مسدودی» دیده شود. اگر سام بعداً مسدودی را بردارد، گزارش قبلی برای بررسی کارکنان باقی می‌ماند.

### بررسی نتیجه

حذف تا تسویهٔ جلسه‌های پیش رو و پرداخت‌های باز صبر می‌کند. هر کس لینک تقویم را داشته باشد زمان جلسه‌هایتان را می‌بیند؛ آن را به کسی ندهید. تیم رسانا همهٔ گزارش‌ها را می‌خواند و منتور نمی‌بیند چه کسی گزارش داده است.

> **نکتهٔ کاربردی**
>
> اگر به‌جای گزینه‌های رزرو «رفع مسدودی» را می‌بینید، این منتور را قبلاً مسدود کرده‌اید. با رفع مسدودی دسترسی برمی‌گردد و گزارش شما باقی می‌ماند.

### رابط‌ها و ابزارهای این کار

- [`POST /v1/reports`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=post+%2Fv1%2Freports)
- [`GET /v1/blocks/{mentor_id}`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=get+%2Fv1%2Fblocks%2F%7Bmentor_id%7D)
- [`DELETE /v1/blocks/{mentor_id}`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=api&item=delete+%2Fv1%2Fblocks%2F%7Bmentor_id%7D)
- [`tajrobe.report_person`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=outward+tajrobe.report_person)
- [`tajrobe.unblock_mentor`](../../../apps/web/public/reference/index.html?lang=fa&product=tajrobe&section=tools&item=write+tajrobe.unblock_mentor)

[صفحهٔ تعاملی](../../explore.html?lang=fa#guide/privacy-safety) · [همهٔ قابلیت‌ها](features.md)

[معرفی](index.md) · **امکانات** · [دستیار و عامل‌ها](agents.md) · [رابط‌ها](interfaces.md) · [راه‌اندازی](deployment.md)
