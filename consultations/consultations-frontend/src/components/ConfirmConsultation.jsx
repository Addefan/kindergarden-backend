const ConfirmConsultation = ({info}) => {
    const date = new Date(info.start_time).getDate()
    const month = new Date(info.start_time).toLocaleString('default', { month: 'long' });
    const hours = new Date(info.start_time).getHours()
    const minutes = new Date(info.start_time).getMinutes()

    return (
        <div>
            Вы подтверждаете запись на консультацию к специалисту
            {info.specialist} на <strong>{month} {date} в {hours}:{minutes.toString().padStart(2, '0')}?</strong>
        </div>
    )
}
export default ConfirmConsultation